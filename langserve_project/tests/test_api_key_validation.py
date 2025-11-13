"""
API 密钥验证测试
用于确保在未配置 API 密钥时正确处理
"""

import os
import sys
from unittest.mock import patch

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_api_key_not_configured():
    """测试 API 密钥未配置时的处理"""
    print("测试 API 密钥未配置场景...")
    
    # 确保 API 密钥未设置
    with patch.dict(os.environ, {'OPENAI_API_KEY': ''}):
        try:
            from app.chain import LangChainApp
            app = LangChainApp()
            assert False, "应该抛出 ValueError 异常"
        except ValueError as e:
            assert "API key is not configured" in str(e)
            print("✅ API 密钥未配置时正确抛出异常")
        except Exception as e:
            assert False, f"意外的异常类型: {type(e).__name__}: {e}"

def test_api_key_is_demo_key():
    """测试 API 密钥为演示密钥时的处理"""
    print("测试 API 密钥为演示密钥场景...")
    
    with patch.dict(os.environ, {'OPENAI_API_KEY': 'your_openai_api_key_here'}):
        try:
            from app.chain import LangChainApp
            app = LangChainApp()
            assert False, "应该抛出 ValueError 异常"
        except ValueError as e:
            assert "API key is not configured" in str(e)
            print("✅ 演示密钥正确抛出异常")
        except Exception as e:
            assert False, f"意外的异常类型: {type(e).__name__}: {e}"

def test_api_key_is_test_key():
    """测试 API 密钥为测试密钥时的处理"""
    print("测试 API 密钥为测试密钥场景...")
    
    with patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-demo-key-for-testing'}):
        try:
            from app.chain import LangChainApp
            app = LangChainApp()
            assert False, "应该抛出 ValueError 异常"
        except ValueError as e:
            assert "API key is not configured" in str(e)
            print("✅ 测试密钥正确抛出异常")
        except Exception as e:
            assert False, f"意外的异常类型: {type(e).__name__}: {e}"

def test_main_app_initialization():
    """测试主应用初始化时的 API 密钥检查"""
    print("测试主应用初始化场景...")
    
    with patch.dict(os.environ, {'OPENAI_API_KEY': ''}):
        try:
            from main import create_app
            app = create_app()
            # 应用应该能创建，但链路由应该不可用
            print("✅ 主应用在 API 密钥未配置时正确创建")
        except Exception as e:
            print(f"❌ 主应用初始化失败: {e}")
            assert False, f"主应用应该能初始化: {e}"

def test_get_app_function():
    """测试 get_app 函数的错误处理"""
    print("测试 get_app 函数场景...")
    
    with patch.dict(os.environ, {'OPENAI_API_KEY': ''}):
        try:
            from app.chain import get_app
            app = get_app()
            assert False, "应该抛出 ValueError 异常"
        except ValueError as e:
            assert "API key is not configured" in str(e)
            print("✅ get_app 函数正确抛出异常")
        except Exception as e:
            assert False, f"意外的异常类型: {type(e).__name__}: {e}"

if __name__ == "__main__":
    print("🔍 开始 API 密钥验证测试\n")
    
    tests = [
        test_api_key_not_configured,
        test_api_key_is_demo_key,
        test_api_key_is_test_key,
        test_main_app_initialization,
        test_get_app_function
    ]
    
    passed = 0
    total = len(tests)
    
    for test_func in tests:
        print(f"\n📋 {test_func.__name__}")
        print("=" * 60)
        try:
            test_func()
            passed += 1
            print("✅ 测试通过")
        except AssertionError as e:
            print(f"❌ 测试失败: {e}")
        except Exception as e:
            print(f"❌ 测试异常: {type(e).__name__}: {e}")
    
    print(f"\n📊 测试结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 所有 API 密钥验证测试通过！")
    else:
        print(f"\n⚠️  {total - passed} 个测试失败")
        sys.exit(1)