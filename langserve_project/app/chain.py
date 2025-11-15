"""
LangChain 应用主文件
现在使用新的智能体实现
"""

from typing import Dict, Any
import os
from dotenv import load_dotenv
from app.agent import get_smart_agent

# 加载环境变量
load_dotenv()

class LangChainApp:
    def __init__(self):
        """初始化 LangChain 应用 - 使用新的智能体"""
        self.agent = self._initialize_agent()
        self.chain = self._create_chain()
    
    def _initialize_agent(self):
        """初始化智能体"""
        try:
            return get_smart_agent()
        except Exception as e:
            # 如果智能体初始化失败，抛出明确的异常
            raise ValueError(f"智能体初始化失败: {str(e)}")
    
    def _create_chain(self):
        """创建处理链 - 使用智能体"""
        from langchain_core.runnables import RunnableLambda

        def process_input(text: str) -> dict:
            return {"input": text}
        
        def process_with_agent(input_data: dict) -> str:
            """使用智能体处理输入"""
            # 调试日志
            print(f"接收到的输入: {input_data}, 类型: {type(input_data)}")
            
            # 处理不同的输入格式
            query = ""
            if isinstance(input_data, dict):
                # 优先检查 query 字段
                query = input_data.get("query", "")
                # 如果没有 query 字段，检查 input 字段
                if not query:
                    query = input_data.get("input", "")
            elif isinstance(input_data, str):
                query = input_data
            
            print(f"提取的查询: {query}")
            
            if not query:
                return "请输入问题"
            
            try:
                # 使用智能体处理查询
                response = self.agent.run(query)
                return response
            except Exception as e:
                return f"处理问题时出现错误：{str(e)}"
        
        # 使用RunnableLambda包装函数，使其成为Runnable
        return (process_input | RunnableLambda(process_with_agent))
    
    def process_question(self, question: str) -> str:
        """处理问题并返回答案"""
        try:
            response = self.agent.run(question)
            return response
        except Exception as e:
            return f"处理问题时出现错误：{str(e)}"
    
    def get_chain(self):
        """获取处理链，用于 LangServe"""
        return self.chain

# 创建全局应用实例（延迟初始化）
app = None

def get_app():
    """获取应用实例，延迟初始化"""
    global app
    if app is None:
        app = LangChainApp()
    return app

def main():
    """命令行执行入口 - 不启动服务器，直接处理用户输入"""
    import argparse
    import sys
    
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(
        description="智能体命令行工具 - 直接运行智能体处理用户查询",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python -m app.chain "你的问题"
  python chain.py "请帮我写一段Python代码"
  python chain.py --query "解释什么是机器学习" --verbose
        """
    )
    
    # 添加参数
    parser.add_argument(
        "query",
        nargs="?",  # 可选的位置参数
        help="要查询的问题或输入内容"
    )
    
    parser.add_argument(
        "--query", "-q",
        dest="query_arg",
        help="要查询的问题（作为命名参数）"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细的处理过程"
    )
    
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="禁用彩色输出"
    )
    
    # 解析参数
    args = parser.parse_args()
    
    # 获取查询内容（支持位置参数和命名参数）
    query = args.query or args.query_arg
    
    if not query:
        # 如果没有提供查询，尝试从标准输入读取
        if sys.stdin.isatty():
            # 交互模式 - 提示用户输入
            try:
                query = input("请输入您的问题（或输入 'quit' 退出）: ").strip()
                if query.lower() in ['quit', 'exit', 'q']:
                    print("再见！")
                    return
            except (KeyboardInterrupt, EOFError):
                print("\n操作被取消，再见！")
                return
        else:
            # 管道模式 - 从标准输入读取
            query = sys.stdin.read().strip()
    
    if not query:
        print("错误：未提供查询内容")
        parser.print_help()
        sys.exit(1)
    
    try:
        # 初始化应用（如果尚未初始化）
        if args.verbose:
            print("正在初始化智能体...")
        
        app = get_app()
        
        if args.verbose:
            print(f"正在处理查询: {query}")
        
        # 处理查询
        response = app.process_question(query)
        
        # 输出结果
        if args.no_color:
            print(response)
        else:
            # 添加一些简单的格式化
            print("=" * 60)
            print("智能体回复:")
            print("=" * 60)
            print(response)
            print("=" * 60)
        
        if args.verbose:
            print(f"处理完成，回复长度: {len(response)} 字符")
    
    except KeyboardInterrupt:
        print("\n操作被用户中断")
        sys.exit(130)
    except Exception as e:
        print(f"错误: 处理查询时发生异常: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()