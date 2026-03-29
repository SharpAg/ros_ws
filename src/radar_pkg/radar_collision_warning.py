#!/usr/bin/env python3
import math, rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_srvs.srv import Trigger
from std_msgs.msg import String

class RadarCollisionWarning(Node):
    def __init__(self):
        super().__init__('radar_collision_warning_node')
        self.declare_parameter('collision_threshold', 0.1)
        self.collision_threshold = self.get_parameter('collision_threshold').value
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self._scan_callback, qos_profile=10)
        self.latest_min_distance = float('inf')
        self._got_scan = False
        self.warning_service = self.create_service(Trigger, 'radar_collision_warning', self._service_callback)
        self.flight_pub = self.create_publisher(String, 'flight_control_cmd', qos_profile=10)
        self.get_logger().info(f"雷达防撞预警节点已启动，碰撞阈值: {self.collision_threshold * 100:.1f}cm")

    def _scan_callback(self, msg: LaserScan):
        valid_ranges = []
        range_min, range_max = msg.range_min, msg.range_max
        for r in msg.ranges:
            if not math.isnan(r) and range_min <= r <= range_max:
                valid_ranges.append(r)
        if valid_ranges:
            self.latest_min_distance = min(valid_ranges)
            self._got_scan = True

    def _service_callback(self, request, response):
        dist = self.latest_min_distance
        threshold = self.collision_threshold
        if not self._got_scan:
            dist = 99.0
            response.success = False
            response.message = "⏳ 等待雷达数据中..."
            self.get_logger().warn("尚未收到雷达数据")
        elif dist < threshold:
            response.success = True
            response.message = f"⚠️ 碰撞危险！距离: {dist * 100:.1f}cm"
            self.get_logger().warn(response.message)
        else:
            response.success = False
            response.message = f"✅ 安全，最近障碍物: {dist * 100:.1f}cm"
            self.get_logger().info(response.message)
        return response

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









