#!/usr/bin/env python3
"""
PX4 智能控制节点
支持自然语言飞行控制 + 雷达防撞

命令列表：
- takeoff [height]   起飞到指定高度（默认5米）
- land               降落
- move <dir> <dist>  向指定方向移动（forward/backward/left/right/up/down）
- goto <x> <y> <z>   飞到指定NED坐标
- yaw <angle_deg>    转向指定角度
- hover              悬停
- estop              紧急停止（立即降落）

防撞：执行 move 前检查雷达，距离 < 0.5m 拒绝执行
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from rclpy.callback_groups import ReentrantCallbackGroup
import numpy as np
import math
import time

# PX4 消息
from px4_msgs.msg import (
    OffboardControlMode,
    TrajectorySetpoint,
    VehicleCommand,
    VehicleLocalPosition,
    VehicleStatus,
)
# 雷达消息
from sensor_msgs.msg import LaserScan

# 自定义 Service
from std_srvs.srv import Trigger


class PX4SmartControl(Node):
    """PX4 智能控制节点"""

    def __init__(self):
        super().__init__('px4_smart_control')

        # QoS 配置（必须与 PX4 匹配）
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )

        # 当前状态
        self.current_position = [0.0, 0.0, 0.0]  # NED 坐标
        self.current_yaw = 0.0
        self.vehicle_status = VehicleStatus()
        self.offboard_setpoint_counter = 0
        
        # 雷达数据
        self.latest_scan = None
        self.min_obstacle_distance = float('inf')
        
        # 目标位置（用于 Offboard 控制）
        self.target_position = [0.0, 0.0, -5.0]  # 默认起飞高度 5m
        self.target_yaw = 0.0
        
        # 防撞参数
        self.collision_threshold = 0.5  # 0.5 米
        self.safety_margin = 0.2  # 安全边距

        # callback group（允许并发）
        self.callback_group = ReentrantCallbackGroup()

        # 订阅：当前位置
        self.position_sub = self.create_subscription(
            VehicleLocalPosition,
            '/fmu/out/vehicle_local_position',
            self.position_callback,
            qos_profile
        )

        # 订阅：飞行状态
        self.status_sub = self.create_subscription(
            VehicleStatus,
            '/fmu/out/vehicle_status',
            self.status_callback,
            qos_profile
        )

        # 订阅：雷达数据
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10  # 使用默认 QoS
        )

        # 发布：Offboard 心跳
        self.offboard_mode_pub = self.create_publisher(
            OffboardControlMode,
            '/fmu/in/offboard_control_mode',
            qos_profile
        )

        # 发布：轨迹设定点
        self.trajectory_pub = self.create_publisher(
            TrajectorySetpoint,
            '/fmu/in/trajectory_setpoint',
            qos_profile
        )

        # 发布：控制命令
        self.vehicle_command_pub = self.create_publisher(
            VehicleCommand,
            '/fmu/in/vehicle_command',
            qos_profile
        )

        # 定时器：10Hz Offboard 心跳 + 位置控制
        self.timer = self.create_timer(0.1, self.timer_callback)

        # Service：智能控制
        self.srv = self.create_service(
            Trigger,
            '/px4_smart_control',
            self.control_callback,
            callback_group=self.callback_group
        )

        self.get_logger().info('PX4 智能控制节点已启动')
        self.get_logger().info('等待连接 PX4...')

    # ==================== 回调函数 ====================

    def position_callback(self, msg: VehicleLocalPosition):
        """更新当前位置"""
        self.current_position = [msg.x, msg.y, msg.z]
        self.current_yaw = msg.heading
        # self.get_logger().debug(f'位置更新: x={msg.x:.2f}, y={msg.y:.2f}, z={msg.z:.2f}')

    def status_callback(self, msg: VehicleStatus):
        """更新飞行状态"""
        self.vehicle_status = msg
        # self.get_logger().debug(f'状态更新: nav_state={msg.nav_state}')

    def scan_callback(self, msg: LaserScan):
        """更新雷达数据"""
        self.latest_scan = msg
        # 计算最小距离（忽略无效值）
        valid_ranges = [r for r in msg.ranges if r > msg.min_range and r < msg.max_range]
        if valid_ranges:
            self.min_obstacle_distance = min(valid_ranges)
        # self.get_logger().debug(f'雷达更新: 最近距离={self.min_obstacle_distance:.2f}m')

    def timer_callback(self):
        """10Hz 心跳 + 位置控制"""
        # 发布 Offboard 心跳
        self.publish_offboard_control_mode()
        
        # 发布目标位置
        self.publish_trajectory_setpoint()

        # 前 10 次循环预热，然后切换到 Offboard 模式并解锁
        if self.offboard_setpoint_counter == 10:
            self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 6.0)
            self.arm()
            self.get_logger().info('已切换到 Offboard 模式并解锁')

        self.offboard_setpoint_counter += 1

    def control_callback(self, request, response):
        """处理控制命令
        
        request.request 格式：
        "takeoff 5"      - 起飞到 5 米
        "land"           - 降落
        "move forward 1" - 向前飞 1 米
        "goto 2 3 -5"    - 飞到 (2, 3, -5)
        "yaw 90"         - 转向 90 度
        "hover"          - 悬停
        "estop"          - 紧急停止
        """
        command_str = request.request.strip().lower()
        self.get_logger().info(f'收到命令: {command_str}')
        
        parts = command_str.split()
        if not parts:
            response.success = False
            response.message = '空命令'
            return response

        cmd = parts[0]
        args = parts[1:]

        try:
            if cmd == 'takeoff':
                height = float(args[0]) if args else 5.0
                return self._cmd_takeoff(height, response)
            
            elif cmd == 'land':
                return self._cmd_land(response)
            
            elif cmd == 'move':
                if len(args) < 2:
                    response.success = False
                    response.message = 'move 需要方向和距离参数，如: move forward 1'
                    return response
                direction = args[0]
                distance = float(args[1])
                return self._cmd_move(direction, distance, response)
            
            elif cmd == 'goto':
                if len(args) < 3:
                    response.success = False
                    response.message = 'goto 需要 x y z 参数，如: goto 2 3 -5'
                    return response
                x, y, z = float(args[0]), float(args[1]), float(args[2])
                return self._cmd_goto(x, y, z, response)
            
            elif cmd == 'yaw':
                if not args:
                    response.success = False
                    response.message = 'yaw 需要角度参数，如: yaw 90'
                    return response
                angle_deg = float(args[0])
                return self._cmd_yaw(angle_deg, response)
            
            elif cmd == 'hover':
                return self._cmd_hover(response)
            
            elif cmd == 'estop':
                return self._cmd_estop(response)
            
            else:
                response.success = False
                response.message = f'未知命令: {cmd}。支持的命令: takeoff, land, move, goto, yaw, hover, estop'
                return response

        except ValueError as e:
            response.success = False
            response.message = f'参数解析错误: {e}'
            return response
        except Exception as e:
            response.success = False
            response.message = f'执行错误: {e}'
            self.get_logger().error(f'命令执行错误: {e}')
            return response

    # ==================== 命令实现 ====================

    def _cmd_takeoff(self, height: float, response):
        """起飞到指定高度"""
        # 防撞检查：确保上方没有障碍物
        if not self._check_safety('up', 0.1):
            response.success = False
            response.message = f'防撞警告：上方 {self.min_obstacle_distance:.2f}m 有障碍物'
            return response
        
        # NED 坐标系，高度为负
        self.target_position = [
            self.current_position[0],
            self.current_position[1],
            -abs(height)
        ]
        self.get_logger().info(f'起飞到 {height} 米')
        response.success = True
        response.message = f'起飞中... 目标高度: {height}m'
        return response

    def _cmd_land(self, response):
        """降落"""
        self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 9.0)  # Land mode
        self.get_logger().info('开始降落')
        response.success = True
        response.message = '降落中...'
        return response

    def _cmd_move(self, direction: str, distance: float, response):
        """向指定方向移动"""
        # 防撞检查
        if not self._check_safety(direction, distance):
            response.success = False
            response.message = f'防撞警告：{direction} 方向 {self.min_obstacle_distance:.2f}m 有障碍物，拒绝执行'
            return response

        # 计算目标位置
        x, y, z = self.current_position
        yaw_rad = self.current_yaw

        if direction == 'forward':
            x += distance * math.cos(yaw_rad)
            y += distance * math.sin(yaw_rad)
        elif direction == 'backward':
            x -= distance * math.cos(yaw_rad)
            y -= distance * math.sin(yaw_rad)
        elif direction == 'left':
            x -= distance * math.sin(yaw_rad)
            y += distance * math.cos(yaw_rad)
        elif direction == 'right':
            x += distance * math.sin(yaw_rad)
            y -= distance * math.cos(yaw_rad)
        elif direction == 'up':
            z -= distance  # NED: 向上为负
        elif direction == 'down':
            z += distance  # NED: 向下为正
        else:
            response.success = False
            response.message = f'未知方向: {direction}。支持: forward, backward, left, right, up, down'
            return response

        self.target_position = [x, y, z]
        self.get_logger().info(f'移动 {direction} {distance}m')
        response.success = True
        response.message = f'移动中... {direction} {distance}m'
        return response

    def _cmd_goto(self, x: float, y: float, z: float, response):
        """飞到指定坐标"""
        # 计算移动方向，做防撞检查
        dx = x - self.current_position[0]
        dy = y - self.current_position[1]
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance > 0.1:
            yaw = math.atan2(dy, dx)
            # 简化检查：检查前方
            if not self._check_safety('forward', distance):
                response.success = False
                response.message = f'防撞警告：目标方向 {self.min_obstacle_distance:.2f}m 有障碍物'
                return response

        self.target_position = [x, y, z]
        self.get_logger().info(f'飞向目标: ({x}, {y}, {z})')
        response.success = True
        response.message = f'飞向 ({x:.1f}, {y:.1f}, {z:.1f})'
        return response

    def _cmd_yaw(self, angle_deg: float, response):
        """转向"""
        self.target_yaw = math.radians(angle_deg)
        self.get_logger().info(f'转向 {angle_deg}°')
        response.success = True
        response.message = f'转向 {angle_deg}°'
        return response

    def _cmd_hover(self, response):
        """悬停（保持当前位置）"""
        self.target_position = self.current_position.copy()
        self.get_logger().info('悬停')
        response.success = True
        response.message = '悬停中'
        return response

    def _cmd_estop(self, response):
        """紧急停止（立即降落）"""
        self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_DO_SET_MODE, 1.0, 9.0)  # Land
        self.disarm()  # 加锁（危险！）
        self.get_logger().warn('紧急停止！')
        response.success = True
        response.message = '紧急停止！降落中...'
        return response

    # ==================== 防撞检查 ====================

    def _check_safety(self, direction: str, distance: float) -> bool:
        """检查移动是否安全
        
        Args:
            direction: 移动方向
            distance: 移动距离
            
        Returns:
            True 表示安全，False 表示有碰撞风险
        """
        # 检查雷达数据是否可用
        if self.latest_scan is None:
            self.get_logger().warn('雷达数据不可用，跳过防撞检查')
            return True  # 没有雷达数据时允许执行（可选：改为 False 更安全）

        # 获取最小距离
        min_dist = self.min_obstacle_distance
        
        # 简化检查：如果最近障碍物 < 阈值 + 距离，拒绝
        if min_dist < self.collision_threshold + self.safety_margin:
            self.get_logger().warn(f'防撞警告：最近障碍物 {min_dist:.2f}m')
            return False

        # 更精确检查：根据方向检查对应扇区的障碍物
        # TODO: 实现扇区检查，根据 direction 和 LaserScan 角度范围过滤
        
        return True

    # ==================== PX4 发布函数 ====================

    def publish_offboard_control_mode(self):
        """发布 Offboard 心跳"""
        msg = OffboardControlMode()
        msg.position = True
        msg.velocity = False
        msg.acceleration = False
        msg.attitude = False
        msg.body_rate = False
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.offboard_mode_pub.publish(msg)

    def publish_trajectory_setpoint(self):
        """发布轨迹设定点"""
        msg = TrajectorySetpoint()
        msg.position = self.target_position
        msg.yaw = self.target_yaw
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.trajectory_pub.publish(msg)

    def publish_vehicle_command(self, command, param1=0.0, param2=0.0):
        """发布控制命令"""
        msg = VehicleCommand()
        msg.command = command
        msg.param1 = param1
        msg.param2 = param2
        msg.target_system = 1
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.from_external = True
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.vehicle_command_pub.publish(msg)

    def arm(self):
        """解锁"""
        self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0)
        self.get_logger().info('已发送解锁命令')

    def disarm(self):
        """加锁"""
        self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 0.0)
        self.get_logger().info('已发送加锁命令')


def main(args=None):
    print('Starting PX4 Smart Control node...')
    rclpy.init(args=args)

    node = PX4SmartControl()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
