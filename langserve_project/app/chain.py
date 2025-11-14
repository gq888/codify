"""
LangChain 应用主文件
包含链式逻辑和业务处理
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI
from langchain.chat_models import init_chat_model
from typing import Dict, Any
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class LangChainApp:
    def __init__(self):
        """初始化 LangChain 应用"""
        self.llm = self._initialize_llm()
        self.chain = self._create_chain()
    
    def _initialize_llm(self) -> ChatOpenAI:
        """初始化语言模型"""
        api_key = os.getenv("OPENAI_API_KEY")
        
        # 如果 API 密钥未配置或为演示密钥，抛出明确的异常
        if not api_key or api_key == "your_openai_api_key_here" or api_key == "sk-demo-key-for-testing":
            raise ValueError("API key is not configured")
        
        return init_chat_model(
            model="Qwen/Qwen3-8B",
            model_provider="openai",
            base_url="https://api.siliconflow.cn/v1",
            openai_api_key=api_key
        )
    
    def _create_chain(self):
        """创建处理链"""
        # 创建提示模板
        prompt = ChatPromptTemplate.from_template(
            "你是一个智能助手。请根据用户的问题提供有帮助的回答。\n\n用户问题：{input}\n\n请提供详细且准确的回答："
        )
        
        # 创建处理链 - 直接处理字符串输入
        def process_input(text: str) -> dict:
            return {"input": text}
        
        chain = (
            process_input
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        return chain
    
    def process_question(self, question: str) -> str:
        """处理问题并返回答案"""
        try:
            response = self.chain.invoke(question)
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