#!/bin/bash
echo "FAST-LIO2依赖安装脚本 - 基于实际安装经验"

# 更新系统
sudo apt update

# 安装ROS2 Humble（如果尚未安装）
# sudo apt install ros-humble-desktop

# 安装必要的ROS2包
sudo apt install -y ros-humble-rosbag2
sudo apt install -y ros-humble-rosbag2-storage-default-plugins
sudo apt install -y ros-humble-rosbag2-storage-mcap

# 安装数学和开发库
sudo apt install -y libeigen3-dev
sudo apt install -y libpcl-dev
sudo apt install -y cmake git build-essential

# 安装Python工具（用于数据转换）
pip install rosbags --user

echo "依赖安装完成"
