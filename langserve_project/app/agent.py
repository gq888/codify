"""
具备工具调用能力的智能体实现
包含多个功能工具的智能体配置和初始化
"""

from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from langchain.chat_models import init_chat_model
from typing import Dict, Any, List, Optional
import os
import json
import datetime
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class SmartAgent:
    def __init__(self):
        """初始化智能体"""
        try:
            # 加载环境变量
            load_dotenv()
            
            # 初始化LLM
            self.llm = self._initialize_llm()
            
            # 创建工具
            self._tools = self._create_tools()
            
            # 初始化智能体
            self._initialize_agent()
            
        except Exception as e:
            raise Exception(f"智能体初始化失败：{str(e)}")
    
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
    
    def _create_tools(self) -> List:
        """创建所有工具"""
        tools = [
            self._create_calculator_tool(),
            self._create_weather_tool(),
            self._create_time_tool(),
            self._create_search_tool()
        ]
        return tools
    
    def _create_calculator_tool(self):
        """创建计算器工具 - 用于数学计算"""
        @tool
        def calculator(expression: str) -> str:
            """
            计算数学表达式
            
            Args:
                expression: 数学表达式，如 "2+2", "10*5", "(3+5)*2"
                
            Returns:
                计算结果或错误信息
            """
            try:
                # 安全评估数学表达式
                allowed_chars = set('0123456789+-*/(). ')
                if not all(c in allowed_chars for c in expression):
                    return "错误：表达式包含非法字符"
                
                result = eval(expression)
                return f"计算结果：{expression} = {result}"
            except Exception as e:
                return f"计算错误：{str(e)}"
        
        return calculator
    
    def _create_weather_tool(self):
        """创建天气查询工具 - 模拟天气信息"""
        @tool
        def weather_query(city: str) -> str:
            """
            获取指定城市的天气信息（模拟数据）
            
            Args:
                city: 城市名称，如 "北京", "上海", "广州"
                
            Returns:
                天气信息字符串
            """
            try:
                # 模拟天气数据
                weather_data = {
                    "北京": {"temp": "25°C", "condition": "晴", "humidity": "45%"},
                    "上海": {"temp": "28°C", "condition": "多云", "humidity": "65%"},
                    "广州": {"temp": "32°C", "condition": "阴", "humidity": "80%"},
                    "深圳": {"temp": "30°C", "condition": "晴", "humidity": "70%"},
                    "杭州": {"temp": "26°C", "condition": "小雨", "humidity": "85%"}
                }
                
                city = city.strip()
                if city in weather_data:
                    data = weather_data[city]
                    return f"{city}天气：温度{data['temp']}，{data['condition']}，湿度{data['humidity']}"
                else:
                    # 对未知城市返回随机模拟数据
                    import random
                    temps = ["20°C", "25°C", "28°C", "30°C", "32°C"]
                    conditions = ["晴", "多云", "阴", "小雨"]
                    humidity = ["45%", "60%", "75%", "85%"]
                    
                    temp = random.choice(temps)
                    condition = random.choice(conditions)
                    hum = random.choice(humidity)
                    
                    return f"{city}天气：温度{temp}，{condition}，湿度{hum}（模拟数据）"
                    
            except Exception as e:
                return f"获取天气信息失败：{str(e)}"
        
        return weather_query
    
    def _create_time_tool(self):
        """创建时间查询工具 - 获取当前时间信息"""
        @tool
        def current_time() -> str:
            """
            获取当前时间和日期信息
            
            Returns:
                当前时间字符串
            """
            try:
                now = datetime.datetime.now()
                date_str = now.strftime("%Y年%m月%d日")
                time_str = now.strftime("%H:%M:%S")
                weekday = now.strftime("%A")
                
                weekdays = {
                    "Monday": "星期一",
                    "Tuesday": "星期二", 
                    "Wednesday": "星期三",
                    "Thursday": "星期四",
                    "Friday": "星期五",
                    "Saturday": "星期六",
                    "Sunday": "星期日"
                }
                
                return f"现在是{date_str} {weekdays.get(weekday, weekday)} {time_str}"
            except Exception as e:
                return f"获取时间失败：{str(e)}"
        
        return current_time
    
    def _create_search_tool(self):
        """创建搜索工具 - 模拟信息搜索"""
        @tool
        def search_info(query: str) -> str:
            """
            搜索相关信息（模拟搜索结果）
            
            Args:
                query: 搜索关键词
                
            Returns:
                搜索结果字符串
            """
            try:
                query = query.strip().lower()
                
                # 模拟搜索数据库
                search_db = {
                    "python": "Python是一种高级编程语言，具有简单易学、功能强大的特点。广泛应用于Web开发、数据科学、人工智能等领域。",
                    "langchain": "LangChain是一个用于构建大语言模型应用的框架，提供了链式调用、工具调用、记忆管理等功能。",
                    "机器学习": "机器学习是人工智能的一个分支，通过算法让计算机从数据中学习规律，实现预测和决策。",
                    "深度学习": "深度学习是机器学习的一个子领域，使用神经网络模拟人脑的学习过程，在图像识别、自然语言处理等领域有重大突破。",
                    "人工智能": "人工智能是计算机科学的一个分支，致力于创造能够执行通常需要人类智能的任务的系统。"
                }
                
                # 查找匹配的内容
                for keyword, content in search_db.items():
                    if keyword in query:
                        return f"搜索结果：{content}"
                
                # 如果没有精确匹配，返回通用回答
                return f"搜索'{query}'：根据相关资料，这是一个常见的问题，涉及多个方面的知识。建议进一步细化搜索关键词以获得更准确的信息。"
                
            except Exception as e:
                return f"搜索失败：{str(e)}"
        
        return search_info
    
    def _initialize_agent(self):
        """初始化智能体 - 使用新的工具调用方式"""
        try:
            # 绑定工具到LLM
            self.agent = self.llm.bind_tools(self._tools)
            
        except Exception as e:
            raise Exception(f"智能体初始化失败：{str(e)}")
    
    def run(self, query: str) -> str:
        """
        运行智能体 - 使用新的工具调用方式
        
        Args:
            query: 用户查询
            
        Returns:
            智能体响应
        """
        try:
            if not query or not query.strip():
                return "错误：查询不能为空"
            
            # 获取当前时间
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 创建系统提示词，包含可用工具信息
            tools_info = []
            for tool in self._tools:
                tools_info.append(f"- {tool.name}: {tool.description}")
            
            system_prompt = f"""当前时间：{current_time}
你是一个有用的AI助手，可以使用以下工具来帮助用户：

{chr(10).join(tools_info)}

请根据用户的问题判断是否需要使用工具。如果使用工具，请直接调用相应的工具函数。
"""
            
            # 准备消息
            messages = [
                ("system", system_prompt),
                ("human", query)
            ]
            
            # 调用LLM
            response = self.agent.invoke(messages)
            
            # 检查是否有工具调用
            if hasattr(response, 'tool_calls') and response.tool_calls:
                # 执行工具调用
                tool_results = []
                for tool_call in response.tool_calls:
                    tool_name = tool_call['name']
                    tool_args = tool_call['args']
                    
                    # 找到对应的工具
                    tool_found = False
                    for tool in self._tools:
                        if tool.name == tool_name:
                            try:
                                # 执行工具
                                tool_result = tool.invoke(tool_args)
                                tool_results.append(f"工具 {tool_name} 的结果：{tool_result}")
                            except Exception as e:
                                tool_results.append(f"工具 {tool_name} 执行失败：{str(e)}")
                            tool_found = True
                            break
                    
                    if not tool_found:
                        tool_results.append(f"未找到工具 {tool_name}")
                
                # 将工具结果添加到消息中
                if tool_results:
                    messages.append(("ai", "\n".join(tool_results)))
                
                # 再次调用LLM获取最终答案
                final_response = self.agent.invoke(messages)
                
                # 如果最终响应有内容，返回它
                if hasattr(final_response, 'content') and final_response.content:
                    return final_response.content
                
                # 如果没有内容，但工具执行成功，返回工具结果
                if tool_results:
                    return '\n'.join(tool_results)
                
                # 否则返回默认消息
                return '工具执行完成，但没有获取到最终响应。'
            
            # 直接返回答案
            return response.content if hasattr(response, 'content') else str(response)
                
        except Exception as e:
            return f"智能体运行错误：{str(e)}"
    
    def get_agent(self):
        """获取智能体实例，用于 LangServe"""
        return self.agent
    
    @property
    def tools(self):
        """获取工具列表"""
        return self._tools

# 创建全局智能体实例（延迟初始化）
smart_agent = None

def get_smart_agent():
    """获取智能体实例，延迟初始化"""
    global smart_agent
    if smart_agent is None:
        smart_agent = SmartAgent()
    return smart_agent