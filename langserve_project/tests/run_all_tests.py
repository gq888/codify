"""
综合测试运行器
运行所有测试并生成报告
"""

import subprocess
import sys
import os

def run_test_file(test_file):
    """运行单个测试文件"""
    print(f"\n🧪 运行 {test_file}")
    print("=" * 70)
    
    try:
        result = subprocess.run(
            [sys.executable, test_file],
            cwd=os.path.dirname(os.path.dirname(test_file)),
            capture_output=True,
            text=True,
            timeout=30
        )
        
        print(result.stdout)
        if result.stderr:
            print("错误输出:")
            print(result.stderr)
        
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"❌ 测试 {test_file} 超时")
        return False
    except Exception as e:
        print(f"❌ 运行测试 {test_file} 失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 开始运行所有测试...")
    
    # 获取测试目录
    test_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 测试文件列表
    test_files = [
        os.path.join(test_dir, "test_project.py"),
        os.path.join(test_dir, "test_api_key_validation.py"),
        os.path.join(test_dir, "test_valid_api_key.py")
    ]
    
    # 运行所有测试
    passed = 0
    total = len(test_files)
    
    for test_file in test_files:
        if os.path.exists(test_file):
            if run_test_file(test_file):
                passed += 1
        else:
            print(f"⚠️  测试文件不存在: {test_file}")
    
    print(f"\n📊 综合测试结果: {passed}/{total} 测试文件通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！系统在各种 API 密钥配置下都正常工作。")
        print("\n📋 测试覆盖场景:")
        print("  ✅ API 密钥未配置")
        print("  ✅ API 密钥为演示密钥")
        print("  ✅ API 密钥为测试密钥")
        print("  ✅ 有效 API 密钥配置")
        print("  ✅ 主应用初始化处理")
        print("\n💡 建议:")
        print("  - 在未配置 API 密钥时，系统会抛出明确的 'API key is not configured' 异常")
        print("  - 主应用可以在没有 API 密钥的情况下启动，但链功能不可用")
        print("  - 代码保持简洁，移除了复杂的模拟逻辑")
    else:
        print(f"\n⚠️  {total - passed} 个测试文件失败")
        sys.exit(1)

if __name__ == "__main__":
    main()