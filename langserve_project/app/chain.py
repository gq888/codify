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