#!/usr/bin/env python3
"""
LangServe智能体集成综合测试
"""

import requests
import json

BASE_URL = "http://localhost:8002"

def test_api(endpoint: str, input_data: dict, expected_contains: str = None, timeout: int = 30) -> dict:
    """测试API端点"""
    try:
        response = requests.post(
            f"{BASE_URL}/{endpoint}",
            json=input_data,
            timeout=timeout
        )
        
        print(f"状态码: {response.status_code}")
        if response.status_code != 200:
            print(f"❌ 请求失败: {response.status_code}")
            print(f"响应: {response.text}")
            return {"success": False, "error": f"HTTP {response.status_code}"}
        
        result = response.json()
        print(f"响应: {result}")
        
        if expected_contains:
            if expected_contains in result.get("output", ""):
                return {"success": True, "output": result.get("output", "")}
            else:
                print(f"❌ 响应不包含期望内容: {expected_contains}")
                return {"success": False, "error": "内容不匹配"}
        
        return {"success": True, "output": result.get("output", "")}
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return {"success": False, "error": str(e)}

def run_comprehensive_tests():
    """运行综合测试"""
    print("🚀 开始LangServe智能体综合测试")
    print("=" * 60)
    
    test_results = []
    
    # 测试1: 基本对话
    print("🧪 测试1: 基本对话...")
    result = test_api("chain/invoke", {"input": {"query": "你好"}}, "你好")
    test_results.append(("基本对话", result["success"]))
    
    # 测试2: 计算器工具
    print("\n🧮 测试2: 计算器工具...")
    result = test_api("chain/invoke", {"input": {"query": "计算 25*4"}}, "100")
    test_results.append(("计算器工具", result["success"]))
    
    # 测试3: 时间工具
    print("\n⏰ 测试3: 时间工具...")
    result = test_api("chain/invoke", {"input": {"query": "现在几点了？"}}, "2025")
    test_results.append(("时间工具", result["success"]))
    
    # 测试4: 天气工具
    print("\n🌤️ 测试4: 天气工具...")
    result = test_api("chain/invoke", {"input": {"query": "北京天气怎么样？"}})
    test_results.append(("天气工具", result["success"]))
    
    # 测试5: 搜索工具
    print("\n🔍 测试5: 搜索工具...")
    result = test_api("chain/invoke", {"input": {"query": "搜索关于Python的信息"}}, "Python")
    test_results.append(("搜索工具", result["success"]))
    
    # 测试6: 组合任务
    print("\n🎯 测试6: 组合任务...")
    result = test_api("chain/invoke", {"input": {"query": "计算 100+200，然后告诉我现在几点了？"}}, "300")
    test_results.append(("组合任务", result["success"]))
    
    # 测试7: 错误处理
    print("\n🛡️ 测试7: 错误处理...")
    result = test_api("chain/invoke", {"input": {"query": "计算 abc+123"}})
    test_results.append(("错误处理", result["success"]))
    
    # 测试8: 空输入
    print("\n⚠️ 测试8: 空输入...")
    result = test_api("chain/invoke", {"input": {"query": ""}})
    test_results.append(("空输入", result["success"]))
    
    # 打印测试报告
    print("\n" + "=" * 60)
    print("📊 测试报告:")
    passed = 0
    total = len(test_results)
    
    for test_name, success in test_results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{status} {test_name}")
        if success:
            passed += 1
    
    print(f"\n📈 总计: {passed}/{total} 测试通过 ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("🎉 所有测试通过！智能体已成功集成到LangServe中！")
    else:
        print("⚠️ 部分测试失败，请检查相关功能")
    
    return passed == total

if __name__ == "__main__":
    success = run_comprehensive_tests()
    exit(0 if success else 1)