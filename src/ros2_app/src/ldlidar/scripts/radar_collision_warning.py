#!/usr/bin/env python3
"""
雷达防撞预警节点 — ROS2 Python 节点

订阅 /scan (LaserScan)，计算最近有效距离，通过 Service 供外部调用。

Service:
  名称: /radar_collision_warning
  类型: std_srvs/srv/Trigger
  响应:
    success: bool   — true=危险, false=安全
    message: str    — 中文描述信息
"""

import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_srvs.srv import Trigger
from std_msgs.msg import String


class RadarCollisionWarning(Node):
    def __init__(self):
        super().__init__('radar_collision_warning_node')

        # ========== 参数 ==========
        self.declare_parameter('collision_threshold', 0.1)  # 10cm
        self.collision_threshold = self.get_parameter('collision_threshold').value
        # ==========================

        # 订阅激光雷达 /scan 话题
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self._scan_callback,
            qos_profile=10
        )

        # 当前最近有效距离（米）
        self.latest_min_distance = float('inf')

        # 创建 ROS2 Service
        self.warning_service = self.create_service(
            Trigger,
            'radar_collision_warning',
            self._service_callback
        )

        # 预留：飞控指令发布器
        self.flight_pub = self.create_publisher(String, 'flight_control_cmd', qos_profile=10)

        self.get_logger().info(
            f"雷达防撞预警节点已启动，碰撞阈值: {self.collision_threshold * 100:.1f}cm"
        )

    # ──────────────────────────────────────────────
    def _scan_callback(self, msg: LaserScan):
        """ LaserScan 回调：过滤无效值，保留最近有效距离 """
        valid_ranges = []
        range_min = msg.range_min
        range_max = msg.range_max

        for r in msg.ranges:
            # 关键修复：用 math.isfinite() 正确过滤 inf/nan/超出范围的值
            if math.isfinite(r) and range_min <= r <= range_max:
                valid_ranges.append(r)

        if valid_ranges:
            self.latest_min_distance = min(valid_ranges)
        else:
            self.latest_min_distance = float('inf')
    # ──────────────────────────────────────────────

    # ──────────────────────────────────────────────
    def _service_callback(self, request, response):
        """ Service 回调：被外部调用时返回当前预警状态 """
        dist = self.latest_min_distance
        threshold = self.collision_threshold

        if dist < threshold:
            response.success = True
            response.message = f"⚠️ 碰撞危险！距离: {dist * 100:.1f}cm (< {threshold * 100:.1f}cm)"
            self.get_logger().warn(response.message)
        else:
            response.success = False
            response.message = f"✅ 安全，最近障碍物: {dist * 100:.1f}cm"
            self.get_logger().info(response.message)

        return response
    # ──────────────────────────────────────────────


def main(args=None):
    rclpy.init(args=args)
    node = RadarCollisionWarning()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
