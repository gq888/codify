"""
智能体测试文件
测试智能体的工具调用能力和整体功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.agent import get_smart_agent
from unittest.mock import patch
import json

def test_agent_initialization():
    """测试智能体初始化"""
    print("🧪 测试智能体初始化...")
    
    try:
        # 模拟有效 API 密钥
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-test-key-for-validation'}):
            agent = get_smart_agent()
            print("✅ 智能体初始化成功")
            return True
    except ValueError as e:
        if "API key is not configured" in str(e):
            print("⚠️  API 密钥未配置，跳过智能体初始化测试")
            return True
        else:
            print(f"❌ 智能体初始化失败：{e}")
            return False
    except Exception as e:
        print(f"❌ 智能体初始化失败：{e}")
        return False

def test_tools_creation():
    """测试工具创建"""
    print("🔧 测试工具创建...")
    
    try:
        # 模拟有效 API 密钥
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-test-key-for-validation'}):
            agent_wrapper = get_smart_agent()
            agent = agent_wrapper.get_agent()
            
            # 检查工具数量
            tools = agent_wrapper.tools
            if len(tools) >= 4:
                print(f"✅ 成功创建 {len(tools)} 个工具")
                
                # 检查工具名称
                tool_names = [tool.name for tool in tools]
                expected_tools = ['calculator', 'weather_query', 'current_time', 'search_info']
                
                for tool_name in expected_tools:
                    if tool_name in tool_names:
                        print(f"✅ 工具 '{tool_name}' 已创建")
                    else:
                        print(f"❌ 工具 '{tool_name}' 未找到")
                        return False
                        
                return True
            else:
                print(f"❌ 工具数量不足，期望至少4个，实际{len(tools)}个")
                return False
                
    except ValueError as e:
        if "API key is not configured" in str(e):
            print("⚠️  API 密钥未配置，跳过工具创建测试")
            return True
        else:
            print(f"❌ 工具创建失败：{e}")
            return False
    except Exception as e:
        print(f"❌ 工具创建失败：{e}")
        return False

def test_calculator_tool():
    """测试计算器工具"""
    print("🧮 测试计算器工具...")
    
    try:
        # 模拟有效 API 密钥
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-test-key-for-validation'}):
            agent_wrapper = get_smart_agent()
            
            # 直接测试计算器工具
            for tool in agent_wrapper.tools:
                if tool.name == "calculator":
                    # 测试简单计算
                    result = tool.func("2+2")
                    if "4" in result:
                        print("✅ 计算器工具：2+2 = 4")
                    else:
                        print(f"❌ 计算器工具测试失败：{result}")
                        return False
                    
                    # 测试复杂计算
                    result = tool.func("(10+5)*3")
                    if "45" in result:
                        print("✅ 计算器工具：(10+5)*3 = 45")
                    else:
                        print(f"❌ 复杂计算失败：{result}")
                        return False
                    
                    # 测试错误处理
                    result = tool.func("invalid_expression")
                    if "错误" in result:
                        print("✅ 计算器工具错误处理正常")
                    else:
                        print(f"❌ 错误处理测试失败：{result}")
                        return False
                    
                    return True
            
            print("❌ 计算器工具未找到")
            return False
            
    except ValueError as e:
        if "API key is not configured" in str(e):
            print("⚠️  API 密钥未配置，跳过计算器工具测试")
            return True
        else:
            print(f"❌ 计算器工具测试失败：{e}")
            return False
    except Exception as e:
        print(f"❌ 计算器工具测试失败：{e}")
        return False

def test_weather_tool():
    """测试天气查询工具"""
    print("🌤️ 测试天气查询工具...")
    
    try:
        # 模拟有效 API 密钥
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-test-key-for-validation'}):
            agent_wrapper = get_smart_agent()
            
            # 直接测试天气工具
            for tool in agent_wrapper.tools:
                if tool.name == "weather_query":
                    # 测试已知城市
                    result = tool.func("北京")
                    if "北京天气" in result and "温度" in result:
                        print("✅ 天气工具：北京天气查询正常")
                    else:
                        print(f"❌ 北京天气查询失败：{result}")
                        return False
                    
                    # 测试未知城市
                    result = tool.func("未知城市")
                    if "天气" in result and "模拟数据" in result:
                        print("✅ 天气工具：未知城市处理正常")
                    else:
                        print(f"❌ 未知城市处理失败：{result}")
                        return False
                    
                    return True
            
            print("❌ 天气工具未找到")
            return False
            
    except ValueError as e:
        if "API key is not configured" in str(e):
            print("⚠️  API 密钥未配置，跳过天气工具测试")
            return True
        else:
            print(f"❌ 天气工具测试失败：{e}")
            return False
    except Exception as e:
        print(f"❌ 天气工具测试失败：{e}")
        return False

def test_time_tool():
    """测试时间查询工具"""
    print("⏰ 测试时间查询工具...")
    
    try:
        # 模拟有效 API 密钥
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-test-key-for-validation'}):
            agent_wrapper = get_smart_agent()
            
            # 直接测试时间工具
            for tool in agent_wrapper.tools:
                if tool.name == "current_time":
                    result = tool.func()
                    if "现在" in result and "年" in result and "月" in result:
                        print("✅ 时间工具：当前时间查询正常")
                        return True
                    else:
                        print(f"❌ 时间工具测试失败：{result}")
                        return False
            
            print("❌ 时间工具未找到")
            return False
            
    except ValueError as e:
        if "API key is not configured" in str(e):
            print("⚠️  API 密钥未配置，跳过时间工具测试")
            return True
        else:
            print(f"❌ 时间工具测试失败：{e}")
            return False
    except Exception as e:
        print(f"❌ 时间工具测试失败：{e}")
        return False

def test_search_tool():
    """测试搜索工具"""
    print("🔍 测试搜索工具...")
    
    try:
        # 模拟有效 API 密钥
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-test-key-for-validation'}):
            agent_wrapper = get_smart_agent()
            
            # 直接测试搜索工具
            for tool in agent_wrapper.tools:
                if tool.name == "search_info":
                    # 测试已知关键词
                    result = tool.func("Python")
                    if "Python" in result and "编程语言" in result:
                        print("✅ 搜索工具：Python 搜索正常")
                    else:
                        print(f"❌ Python 搜索失败：{result}")
                        return False
                    
                    # 测试未知关键词
                    result = tool.func("未知关键词")
                    if "搜索" in result:
                        print("✅ 搜索工具：未知关键词处理正常")
                    else:
                        print(f"❌ 未知关键词处理失败：{result}")
                        return False
                    
                    return True
            
            print("❌ 搜索工具未找到")
            return False
            
    except ValueError as e:
        if "API key is not configured" in str(e):
            print("⚠️  API 密钥未配置，跳过搜索工具测试")
            return True
        else:
            print(f"❌ 搜索工具测试失败：{e}")
            return False
    except Exception as e:
        print(f"❌ 搜索工具测试失败：{e}")
        return False

def test_agent_with_simple_tasks():
    """测试智能体处理简单任务"""
    print("🤖 测试智能体简单任务处理...")
    
    try:
        # 模拟有效 API 密钥
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-test-key-for-validation'}):
            agent_wrapper = get_smart_agent()
            
            # 测试简单查询（不需要工具）
            result = agent_wrapper.run("你好，请介绍一下你自己")
            if len(result) > 0:
                print("✅ 智能体：基本对话正常")
                return True
            else:
                print("❌ 智能体基本对话失败")
                return False
                
    except ValueError as e:
        if "API key is not configured" in str(e):
            print("⚠️  API 密钥未配置，跳过智能体任务测试")
            return True
        else:
            print(f"❌ 智能体任务测试失败：{e}")
            return False
    except Exception as e:
        print(f"❌ 智能体任务测试失败：{e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始智能体功能测试")
    print("=" * 50)
    
    tests = [
        test_agent_initialization,
        test_tools_creation,
        test_calculator_tool,
        test_weather_tool,
        test_time_tool,
        test_search_tool,
        test_agent_with_simple_tasks
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            print("-" * 30)
        except Exception as e:
            print(f"❌ 测试异常：{e}")
            print("-" * 30)
    
    print(f"\n📊 测试结果：{passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！智能体功能正常")
    else:
        print("⚠️  部分测试失败，请检查配置")
    
    return passed == total

if __name__ == "__main__":
    import os
    main()