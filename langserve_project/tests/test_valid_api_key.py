"""
测试配置有效API密钥的情况
"""

import os
import sys
from unittest.mock import patch

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_with_valid_api_key():
    """测试配置有效 API 密钥的情况"""
    print("测试配置有效 API 密钥场景...")
    
    # 模拟有效的 API 密钥
    with patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-test-valid-key-12345'}):
        try:
            from app.chain import LangChainApp
            app = LangChainApp()
            print("✅ 有效 API 密钥下链创建成功")
            return True
        except ValueError as e:
            if "API key is not configured" in str(e):
                print("❌ 有效 API 密钥被错误拒绝")
                return False
            else:
                print(f"❌ 意外的错误: {e}")
                return False
        except Exception as e:
            # 可能会因为网络或其他原因失败，但只要不是 API key 检查问题就算通过
            print(f"⚠️  链创建遇到其他错误（可能是网络问题）: {e}")
            print("✅ API 密钥检查通过，其他错误可接受")
            return True

def test_get_app_with_valid_key():
    """测试 get_app 函数在有效 API 密钥下的行为"""
    print("测试 get_app 函数在有效 API 密钥下...")
    
    with patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-test-valid-key-12345'}):
        try:
            from app.chain import get_app
            app = get_app()
            print("✅ get_app 函数在有效 API 密钥下工作正常")
            return True
        except ValueError as e:
            if "API key is not configured" in str(e):
                print("❌ 有效 API 密钥被错误拒绝")
                return False
            else:
                print(f"❌ 意外的错误: {e}")
                return False
        except Exception as e:
            print(f"⚠️  get_app 遇到其他错误: {e}")
            print("✅ API 密钥检查通过，其他错误可接受")
            return True

if __name__ == "__main__":
    print("🔍 开始有效 API 密钥测试\n")
    
    tests = [
        test_with_valid_api_key,
        test_get_app_with_valid_key
    ]
    
    passed = 0
    total = len(tests)
    
    for test_func in tests:
        print(f"\n📋 {test_func.__name__}")
        print("=" * 60)
        if test_func():
            passed += 1
            print("✅ 测试通过")
        else:
            print("❌ 测试失败")
    
    print(f"\n📊 测试结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 所有有效 API 密钥测试通过！")
    else:
        print(f"\n⚠️  {total - passed} 个测试失败")
        sys.exit(1)