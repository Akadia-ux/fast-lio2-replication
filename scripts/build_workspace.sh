#!/bin/bash
echo "FAST-LIO2工作空间编译脚本"

# 设置ROS2环境
source /opt/ros/humble/setup.bash

# 编译命令（基于实际使用）
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release

echo "编译完成！"
echo "请运行: source install/setup.bash"
