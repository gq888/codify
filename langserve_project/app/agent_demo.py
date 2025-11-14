#!/usr/bin/env python3
"""
智能体演示脚本
展示具备工具调用能力的智能体的各种功能
"""

import os
import sys
from typing import Optional

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.agent import get_smart_agent

def print_separator():
    """打印分隔线"""
    print("=" * 60)

def demo_calculator():
    """演示计算器工具"""
    print("🧮 计算器工具演示")
    print("-" * 30)
    
    queries = [
        "帮我计算 15 + 27",
        "25 乘以 4 等于多少",
        "计算 (100 - 25) 除以 3",
        "88 除以 4 再加上 12"
    ]
    
    agent = get_smart_agent()
    
    for query in queries:
        print(f"❓ {query}")
        try:
            result = agent.run(query)
            print(f"✅ {result}")
        except Exception as e:
            print(f"❌ 错误：{e}")
        print()

def demo_weather():
    """演示天气查询工具"""
    print("🌤️ 天气查询工具演示")
    print("-" * 30)
    
    queries = [
        "北京今天的天气怎么样",
        "上海明天会下雨吗",
        "广州现在的温度是多少",
        "深圳的天气情况"
    ]
    
    agent = get_smart_agent()
    
    for query in queries:
        print(f"❓ {query}")
        try:
            result = agent.run(query)
            print(f"✅ {result}")
        except Exception as e:
            print(f"❌ 错误：{e}")
        print()

def demo_time():
    """演示时间查询工具"""
    print("⏰ 时间查询工具演示")
    print("-" * 30)
    
    queries = [
        "现在几点了",
        "今天的日期是几号",
        "现在是什么时间",
        "今天是星期几"
    ]
    
    agent = get_smart_agent()
    
    for query in queries:
        print(f"❓ {query}")
        try:
            result = agent.run(query)
            print(f"✅ {result}")
        except Exception as e:
            print(f"❌ 错误：{e}")
        print()

def demo_search():
    """演示搜索工具"""
    print("🔍 搜索工具演示")
    print("-" * 30)
    
    queries = [
        "什么是Python编程语言",
        "机器学习的基本概念",
        "人工智能的发展历程",
        "深度学习有哪些应用"
    ]
    
    agent = get_smart_agent()
    
    for query in queries:
        print(f"❓ {query}")
        try:
            result = agent.run(query)
            print(f"✅ {result}")
        except Exception as e:
            print(f"❌ 错误：{e}")
        print()

def demo_combined_tasks():
    """演示组合任务"""
    print("🎯 组合任务演示")
    print("-" * 30)
    
    queries = [
        "现在是几点，北京天气怎么样",
        "帮我计算 25*4，然后告诉我Python是什么",
        "今天日期是多少，顺便介绍下机器学习",
        "深圳天气如何，再帮我算一下 100+200"
    ]
    
    agent = get_smart_agent()
    
    for query in queries:
        print(f"❓ {query}")
        try:
            result = agent.run(query)
            print(f"✅ {result}")
        except Exception as e:
            print(f"❌ 错误：{e}")
        print()

def demo_error_handling():
    """演示错误处理"""
    print("⚠️ 错误处理演示")
    print("-" * 30)
    
    queries = [
        "",  # 空查询
        "计算 abc + def",  # 无效计算
        "查询火星的天气",  # 未知地点
        "搜索一些不存在的信息xyz"  # 无结果搜索
    ]
    
    agent = get_smart_agent()
    
    for query in queries:
        if query:
            print(f"❓ {query}")
        else:
            print("❓ （空查询）")
        try:
            result = agent.run(query)
            print(f"✅ {result}")
        except Exception as e:
            print(f"❌ 错误：{e}")
        print()

def main():
    """主函数"""
    print("🚀 LangChain 智能体功能演示")
    print("本演示展示了具备工具调用能力的智能体的各种功能")
    print_separator()
    
    try:
        # 演示各个功能
        demo_calculator()
        print_separator()
        
        demo_weather()
        print_separator()
        
        demo_time()
        print_separator()
        
        demo_search()
        print_separator()
        
        demo_combined_tasks()
        print_separator()
        
        demo_error_handling()
        print_separator()
        
        print("🎉 演示完成！")
        print("智能体展示了以下能力：")
        print("  🧮 数学计算")
        print("  🌤️ 天气查询") 
        print("  ⏰ 时间查询")
        print("  🔍 信息搜索")
        print("  🎯 组合任务处理")
        print("  ⚠️ 错误处理")
        
    except KeyboardInterrupt:
        print("\n\n演示被用户中断")
    except Exception as e:
        print(f"\n演示过程中出现错误：{e}")
        print("请确保已正确配置 OpenAI API 密钥")

if __name__ == "__main__":
    main()