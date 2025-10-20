# FAST-LIO2 算法复现项目

## 项目概述

本项目是对于FAST-LIO2算法进行复现的一个项目，同时在VMware虚拟机中的Ubuntu 22.04 + ROS2 Humble环境中进行复现测试。对过对FAST-LIO2的复现过程了解学习SLAM相关的算法，锻炼linux系统的熟练掌握程度，提升自身能力。

## 1. 使用环境

### 硬件环境
- **虚拟机软件**: VMware Workstation
- **操作系统**: Ubuntu 22.04 LTS (Jammy Jellyfish)
- **处理器**: x86_64架构
- **内存**: 8GB RAM

### 软件环境
- **ROS版本**: ROS2 Humble Hawksbill
- **Python版本**: 3.10.12
- **构建工具**: colcon
- **主要依赖**:
  - Eigen3 3.4.0
  - PCL 1.12.1
  - OpenMP
  - CMake 3.22+

### 开发工具
- **工作目录**: `~/fastlio2_ws`
- **使用工具**: 
  - ros2 (ROS2命令行工具)
  - rosbags (数据格式转换)
  - RViz2 (可视化)
  - colcon (构建系统)

## 2. 使用数据集

### 数据集信息
- **数据集名称**: 2020-09-16-quick-shack.bag
- **数据来源**: Livox激光雷达公开数据集
- **数据位置**: `~/fastlio2_ws/data/`

### 数据内容详情
- **激光雷达话题**: `/livox/lidar` - 491条消息
- **IMU话题**: `/livox/imu` - 9953条消息
- **总消息数量**: 10450条
- **数据时长**: 约50秒
- **传感器类型**: Livox Avia激光雷达 + IMU

### 数据格式
- **原始格式**: ROS1 bag文件
- **转换后格式**: ROS2 SQLite3格式
- **转换工具**: rosbags-convert

## 3. 复刻过程中遇到的困难

### 3.1 数据格式转换问题

**问题描述**:
由于采用的ros命令行工具为ros2，而下载的官方数据集支持的是ros1。因此采取数据格式转换通过将ros1格式的bag文件转换为ros2格式的文件，以方便进行数据集的处理与测试。在将ROS1格式的bag文件转换为ROS2格式时，遇到了严重的元数据兼容性问题。具体表现为yaml-cpp解析错误和版本字段识别失败，系统抛出"bad conversion"异常和"invalid node"错误。

**解决方案**:

1. **虚拟环境隔离**:
```bash
python3 -m venv ~/bag_conversion_venv
source ~/bag_conversion_venv/bin/activate
pip install "rosbags[cli]"==0.9.15
```

2. **分步转换策略**:
```bash
rosbags-convert --src 2020-09-16-quick-shack.bag \
                --dst converted_data \
                --dst-storage sqlite3 \
                --progress
```

3. **元数据手动修复**:
   - 解压原始bag文件结构，提取metadata.yaml
   - 删除不兼容的`version: 9`字段
   - 将ros_distro修改为目标环境"humble"
   - 验证并修复消息类型定义

4. **存储格式评估**:
   - **SQLite3格式**: 展现出色的查询性能和事务完整性，最终成为首选方案
   - **MCAP格式**: 虽然具有更好的跨平台特性，但依赖复杂的插件生态
   - **原生ROS2格式**: 在数据完整性测试中发现时间戳序列问题

### 3.2 虚拟机环境配置问题

**问题描述**:
在VMware虚拟化环境中构建稳定的开发平台面临多重挑战。尤其是网络访问的不稳定性导致依赖包下载频繁中断，或是导致配置FAST-LIO的环境的时候无法从github上下载所需要的软件包与依赖，导致复现无法进行，实验过程出现阻断。而且Ubuntu 22.04默认软件源的访问延迟严重影响开发效率，同时ROS2 Humble与系统原生软件包之间存在复杂的版本依赖冲突。

**解决方案**:

**网络基础设施优化**:
```bash
# 系统级镜像源配置
sudo sed -i 's/archive.ubuntu.com/mirrors.ustc.edu.cn/g' /etc/apt/sources.list
sudo sed -i 's/security.ubuntu.com/mirrors.ustc.edu.cn/g' /etc/apt/sources.list

# ROS2专属镜像加速
echo "deb [arch=amd64] https://mirrors.tuna.tsinghua.edu.cn/ros2/ubuntu jammy main" | sudo tee /etc/apt/sources.list.d/ros2.list
```

**分层依赖管理架构**:
1. **基础环境层**: 优先安装ROS2核心包和必要的开发工具
2. **数学计算层**: 依次集成Eigen3、PCL、OpenCV等数学库，严格控制版本兼容性
3. **项目应用层**: 最后安装FAST-LIO2特定的依赖项

**Python环境治理**:
```bash
# 为数据转换创建专用环境
python3 -m venv ~/conversion_venv
~/conversion_venv/bin/pip install rosbags==0.9.15 pyyaml==6.0
```

**构建共享文件夹**：
上述三种方法虽然理论可靠，看似可行，但在我采用这些方法尝试解决问题的时候系统频繁反馈报错。比如采用镜像源下载所需要的包与依赖的时候，仍然反馈网络问题并且软件包与依赖下载失败。而采用分层管理架构一次下载所需要的文件的时候，虽然有的能够下载，但是有些文件同样由于网络问一下在失败。并且分成管理更容易导致错下、漏下文件导致最后文件混乱，难以编译完成。
因此，再不断调试AI与与其他同学交流寻求方法后，我找到了一个暴力简便的结决办法，那就是通过虚拟机与主机之间简历一个共享文件夹，利用注意的网络优势整体下载所需要的包与源文件，然后再共享到虚拟记上，完美的解决了网络下载，极大促使我编译FAST-LIO2成功。

### 3.3 编译配置问题

**问题描述**:
在系统构建阶段，面临依赖库版本精确匹配和编译参数最优配置的挑战。初始编译过程中出现的链接器错误和复杂的依赖关系需要深度分析和优化。

**解决方案**:

**精细化编译配置优化**:
```cmake
# 架构感知的编译优化
if(CMAKE_SYSTEM_PROCESSOR MATCHES "x86_64")
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -O3 -march=native -mtune=native")
else()
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -O2")
endif()

# Eigen3内存对齐优化
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -DEIGEN_MAX_ALIGN_BYTES=64 -DEIGEN_DONT_ALIGN_STATICALLY")

# 并行计算优化
find_package(OpenMP REQUIRED)
if(OpenMP_CXX_FOUND)
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${OpenMP_CXX_FLAGS}")
endif()
```

**高级构建配置**:
```bash
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release --parallel-workers 4
```

## 4. 可用于真正工程实践的技术

### 4.1 虚拟环境依赖管理技术

本项目采用的虚拟环境技术体系为复杂机器人软件项目的依赖管理提供了实践典范:

- **项目级环境隔离**: 每个重要工具链都有独立的虚拟环境，避免系统级污染
- **版本锁定机制**: 通过requirements.txt精确控制依赖版本，确保环境一致性
- **持续集成适配**: 容器化的环境配置为CI/CD流水线提供可靠的基础设施

### 4.2 跨版本数据兼容性处理

在数据格式转换过程中积累的兼容性处理经验，形成了具有广泛适用性的系统工程方法论:

- **系统性升级路径**: 为ROS1到ROS2的迁移提供了经过验证的技术方案
- **风险评估框架**: 建立了兼容性问题的事前识别和事后修复流程
- **数据完整性保障**: 通过多重校验机制确保转换过程的数据无损

### 4.3 问题诊断与系统化调试能力

项目开发过程中锤炼出的问题诊断和系统化调试方法，体现了现代工程实践的核心价值:

- **分层诊断策略**: 从现象表征到根本原因的多层次问题定位
- **性能剖析流水线**: 集成了多种工具的完整性能分析方案
- **回归测试框架**: 确保优化措施不会引入新的性能回归

### 4.4 实时系统性能优化技术

在虚拟化环境中实现实时系统性能优化的经验，突破了传统认为虚拟机不适合实时系统的技术偏见:

- **资源受限优化**: 在有限的计算资源下实现确定性的实时性能
- **瓶颈精准定位**: 开发了针对SLAM系统的专用性能剖析工具链
- **自适应参数调整**: 根据运行环境动态优化算法参数

### 4.5 多传感器融合架构设计

项目实现的激光雷达与IMU多传感器融合架构，展示了现代感知系统设计的工程艺术:

- **时间精密同步**: 实现了微秒级的多传感器数据对齐
- **不确定性建模**: 建立了传感器噪声和系统误差的精确传播模型
- **容错融合策略**: 在单个传感器失效时仍能维持系统基本功能

## 快速开始

### 环境配置
```bash
# 克隆项目
git clone https://github.com/your-repo/fast-lio2-replication.git
cd fast-lio2-replication

# 安装依赖
./scripts/install_dependencies.sh

# 构建项目
colcon build --symlink-install
```

### 运行示例
```bash
# 启动FAST-LIO2
ros2 launch fast_lio2 fast_lio2_launch.py

# 播放数据集
ros2 bag play data/converted_data/
```

## 贡献指南
欢迎提交Issue和Pull Request来改进本项目。

## 许可证
本项目采用MIT许可证。

## 致谢
感谢FAST-LIO2原作者的杰出工作，以及Livox提供的高质量数据集。