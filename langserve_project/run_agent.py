#!/usr/bin/env python3
"""
智能体命令行执行脚本
提供简单的入口点来运行智能体，无需启动服务器
"""

import sys
import os

# 将当前目录添加到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入并运行主函数
from app.chain import main

if __name__ == "__main__":
    main()