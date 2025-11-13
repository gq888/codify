"""
项目测试脚本
用于验证 LangServe 项目的基本功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """测试必要的模块导入"""
    print("正在测试模块导入...")
    
    try:
        from app.chain import LangChainApp
        print("✅ LangChainApp 导入成功")
    except ImportError as e:
        print(f"❌ LangChainApp 导入失败: {e}")
        return False
    
    try:
        from main import create_app
        print("✅ FastAPI 应用导入成功")
    except ImportError as e:
        print(f"❌ FastAPI 应用导入失败: {e}")
        return False
    
    try:
        from config.settings import Settings
        print("✅ 配置设置导入成功")
    except ImportError as e:
        print(f"❌ 配置设置导入失败: {e}")
        return False
    
    return True

def test_chain_creation():
    """测试链创建"""
    print("\n正在测试链创建...")
    
    try:
        from app.chain import LangChainApp
        
        # 检查环境变量
        if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
            print("⚠️  未设置 OPENAI_API_KEY，测试 API 密钥检查机制")
            try:
                app = LangChainApp()
                print("❌ 链创建失败: 应该在 API 密钥未配置时抛出异常")
                return False
            except ValueError as e:
                if "API key is not configured" in str(e):
                    print("✅ API 密钥检查机制工作正常")
                    return True
                else:
                    print(f"❌ 意外的异常: {e}")
                    return False
            except Exception as e:
                print(f"❌ 链创建失败: {e}")
                return False
        
        # 尝试创建应用实例
        app = LangChainApp()
        print("✅ 链创建成功")
        return True
        
    except Exception as e:
        print(f"❌ 链创建失败: {e}")
        return False

def test_fastapi_app():
    """测试 FastAPI 应用创建"""
    print("\n正在测试 FastAPI 应用创建...")
    
    try:
        from main import create_app
        app = create_app()
        print("✅ FastAPI 应用创建成功")
        return True
    except Exception as e:
        print(f"❌ FastAPI 应用创建失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始 LangServe 项目测试\n")
    
    tests = [
        ("模块导入测试", test_imports),
        ("链创建测试", test_chain_creation),
        ("FastAPI 应用测试", test_fastapi_app)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("=" * 50)
        if test_func():
            passed += 1
            print(f"✅ {test_name} 通过")
        else:
            print(f"❌ {test_name} 失败")
    
    print(f"\n📊 测试结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！项目配置正确。")
        print("\n下一步：")
        print("1. 设置 OPENAI_API_KEY 环境变量")
        print("2. 运行: python main.py 启动服务")
        print("3. 访问: http://localhost:8000/docs")
    else:
        print("\n⚠️  部分测试失败，请检查错误信息并修复问题。")
        sys.exit(1)

if __name__ == "__main__":
    main()