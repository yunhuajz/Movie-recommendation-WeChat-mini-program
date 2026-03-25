#!/usr/bin/env python3
"""
电影推荐系统 - 环境安装脚本
一键安装所有依赖
"""

import subprocess
import sys
import os

def run_command(command, description):
    """运行命令并显示结果"""
    print(f"\n{'='*60}")
    print(f"📦 {description}")
    print(f"{'='*60}")
    print(f"命令: {command}\n")

    result = subprocess.run(command, shell=True, capture_output=False)
    if result.returncode != 0:
        print(f"❌ 安装失败: {description}")
        return False
    print(f"✅ {description} 完成")
    return True

def check_python_version():
    """检查 Python 版本"""
    print(f"\n{'='*60}")
    print("🔍 检查 Python 版本")
    print(f"{'='*60}")

    version = sys.version_info
    print(f"当前 Python 版本: {version.major}.{version.minor}.{version.micro}")

    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ 需要 Python 3.9 或更高版本")
        return False

    print("✅ Python 版本符合要求")
    return True

def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           🎬 电影推荐系统 - 环境安装脚本                      ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # 检查 Python 版本
    if not check_python_version():
        sys.exit(1)

    # 安装依赖
    if not run_command("pip install --upgrade pip", "升级 pip"):
        print("⚠️ pip 升级失败，尝试继续安装...")

    if not run_command("pip install -r requirements.txt", "安装项目依赖"):
        print("❌ 依赖安装失败")
        sys.exit(1)

    # 验证安装
    print(f"\n{'='*60}")
    print("✅ 验证安装")
    print(f"{'='*60}")

    try:
        import django
        print(f"✅ Django {django.VERSION} 安装成功")
    except ImportError:
        print("❌ Django 安装失败")
        sys.exit(1)

    try:
        import torch
        print(f"✅ PyTorch {torch.__version__} 安装成功")
    except ImportError:
        print("❌ PyTorch 安装失败")
        sys.exit(1)

    try:
        import numpy
        print(f"✅ NumPy {numpy.__version__} 安装成功")
    except ImportError:
        print("❌ NumPy 安装失败")
        sys.exit(1)

    try:
        import pandas
        print(f"✅ Pandas {pandas.__version__} 安装成功")
    except ImportError:
        print("❌ Pandas 安装失败")
        sys.exit(1)

    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           🎉 环境安装完成！                                  ║
║                                                              ║
║   下一步:                                                    ║
║   1. 初始化数据库:                                           ║
║      cd django/mysite                                        ║
║      python manage.py migrate                                ║
║                                                              ║
║   2. 启动服务器:                                             ║
║      python run_server.py                                    ║
║                                                              ║
║   3. 配置微信小程序                                          ║
║      详见 SETUP.md                                           ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)

if __name__ == "__main__":
    main()
