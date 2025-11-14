#!/usr/bin/env python3
"""
LangServe集成测试 - 验证智能体与LangServe的兼容性
"""

import requests
import json

BASE_URL = "http://localhost:8002"

def test_api(endpoint: str, input_data: dict, expected_contains: str = None) -> bool:
    """测试API端点"""
    try:
        response = requests.post(
            f"{BASE_URL}/{endpoint}",
            json=input_data,
            timeout=10
        )
        
        print(f"状态码: {response.status_code}")
        if response.status_code != 200:
            print(f"❌ 请求失败: {response.status_code}")
            print(f"响应: {response.text}")
            return False
        
        result = response.json()
        print(f"响应: {result}")
        
        if expected_contains:
            if expected_contains in result.get("output", ""):
                return True
            else:
                print(f"❌ 响应不包含期望内容: {expected_contains}")
                return False
        
        return True
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

def test_langserve_integration():
    """测试LangServe集成的智能体功能"""
    
    print("🚀 开始LangServe集成测试")
    print("=" * 50)
    
    # 测试基本对话
    print("🧪 测试基本对话...")
    test_api("chain/invoke", {"input": {"query": "你好"}})
    
    # 测试计算器工具
    print("\n🧮 测试计算器工具...")
    test_api("chain/invoke", {"input": {"query": "计算 5*3"}}, "15")
    
    # 测试时间工具
    print("\n⏰ 测试时间工具...")
    test_api("chain/invoke", {"input": {"query": "现在几点了？"}})
    
    # 测试天气工具
    print("\n🌤️ 测试天气工具...")
    test_api("chain/invoke", {"input": {"query": "北京天气怎么样？"}})
    
    # 测试搜索工具
    print("\n🔍 测试搜索工具...")
    test_api("chain/invoke", {"input": {"query": "搜索关于人工智能的信息"}})
    
    print("\n" + "=" * 50)
    print("🎉 LangServe集成测试完成！")

if __name__ == "__main__":
    test_langserve_integration()