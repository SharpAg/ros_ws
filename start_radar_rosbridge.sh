#!/bin/bash
set -e

ROS_WS=~/ros_ws
LIDAR_PKG_NAME=ldlidar
RADAR_PKG_NAME=radar_pkg
RADAR_NODE_NAME=radar_collision_warning

echo "🔹 加载 ROS2 Jazzy 环境..."
source /opt/ros/jazzy/setup.bash
source $ROS_WS/install/setup.bash

echo "🔹 启动 rosbridge_server（WebSocket :8080）..."
pkill -f rosbridge_websocket || true
ros2 launch rosbridge_server rosbridge_websocket_launch.xml port:=8080 \
  > $ROS_WS/rosbridge.log 2>&1 &
echo "✅ rosbridge 已启动，PID=$! 日志: tail -f $ROS_WS/rosbridge.log"

echo "🔹 启动激光雷达节点..."
pkill -f "$LIDAR_PKG_NAME" || true
ros2 launch ldlidar ld19.launch.py \
  > $ROS_WS/ldlidar.log 2>&1 &
echo "✅ 激光雷达已启动，PID=$!"

echo "🔹 启动雷达防撞预警节点..."
pkill -f "$RADAR_NODE_NAME" || true
ros2 run $RADAR_PKG_NAME $RADAR_NODE_NAME \
  > $ROS_WS/radar_node.log 2>&1 &
echo "✅ 雷达预警节点已启动，PID=$!"

echo ""
echo "🎉 服务启动完成！"
echo "  rosbridge: ws://$(hostname -I | awk '{print $1}'):8080"
echo "  Service:  /radar_collision_warning"
echo "  Topic:    /scan"
echo ""
echo "🛑 停止: pkill -f rosbridge_websocket && pkill -f $LIDAR_PKG_NAME && pkill -f $RADAR_NODE_NAME"
