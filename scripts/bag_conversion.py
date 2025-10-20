#!/usr/bin/env python3
"""
Bag文件转换脚本 - 基于实际转换经验

实际遇到的问题：
1. 元数据文件格式不兼容
2. 存储插件识别错误  
3. 版本冲突问题
"""

import os
import subprocess
import sys

def convert_with_virtual_env(input_bag, output_dir):
    """
    使用虚拟环境进行转换（实际有效的方法）
    """
    print("使用虚拟环境方法进行转换...")
    
    # 创建虚拟环境（如果不存在）
    venv_path = os.path.expanduser("~/bag_conversion_venv")
    if not os.path.exists(venv_path):
        print("创建虚拟环境...")
        subprocess.run(["python3", "-m", "venv", venv_path])
    
    # 在虚拟环境中安装rosbags
    pip_path = os.path.join(venv_path, "bin", "pip")
    subprocess.run([pip_path, "install", "rosbags"])
    
    # 使用虚拟环境中的rosbags-convert
    rosbags_path = os.path.join(venv_path, "bin", "rosbags-convert")
    cmd = [
        rosbags_path,
        "--src", input_bag,
        "--dst", output_dir,
        "--dst-storage", "sqlite3"
    ]
    
    print(f"执行命令: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("转换成功！")
        
        # 修复元数据文件（基于实际问题）
        metadata_file = os.path.join(output_dir, "metadata.yaml")
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r') as f:
                content = f.read()
            
            # 移除有问题的version字段
            content = content.replace("version: 9", "")
            content = content.replace("ros_distro: rosbags", "ros_distro: humble")
            
            with open(metadata_file, 'w') as f:
                f.write(content)
            print("已修复元数据文件")
        
        return True
    else:
        print(f"转换失败: {result.stderr}")
        return False

def main():
    if len(sys.argv) != 3:
        print("用法: python3 bag_conversion.py <输入bag文件> <输出目录>")
        print("示例: python3 bag_conversion.py data/input.bag data/output")
        sys.exit(1)
    
    input_bag = sys.argv[1]
    output_dir = sys.argv[2]
    
    if not os.path.exists(input_bag):
        print(f"错误: 输入文件 {input_bag} 不存在")
        sys.exit(1)
    
    success = convert_with_virtual_env(input_bag, output_dir)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
