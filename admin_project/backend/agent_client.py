import requests
import json
from typing import Dict, Any, Optional
try:
    from .config import AGENT_SERVICE_URL, CHAIN_INVOKE_ENDPOINT
except ImportError:
    from config import AGENT_SERVICE_URL, CHAIN_INVOKE_ENDPOINT
import asyncio
import aiohttp

class AgentService:
    def __init__(self):
        self.base_url = AGENT_SERVICE_URL
        self.chain_endpoint = CHAIN_INVOKE_ENDPOINT
        self.timeout = 30  # 30秒超时
    
    async def send_message(self, message: str) -> Dict[str, Any]:
        """发送消息到智能体服务"""
        url = f"{self.base_url}{self.chain_endpoint}"
        payload = {
            "input": message
        }
        
        print(f"发送请求到: {url}")
        print(f"请求负载: {payload}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=self.timeout),
                    headers={"Content-Type": "application/json"}
                ) as response:
                    print(f"响应状态: {response.status}")
                    response_text = await response.text()
                    print(f"响应内容: {response_text}")
                    if response.status == 200:
                        result = json.loads(response_text)
                        # 提取智能体响应
                        if "output" in result:
                            return {
                                "status": "success",
                                "response": result["output"]
                            }
                        else:
                            return {
                                "status": "error",
                                "response": "智能体返回格式错误",
                                "error": "Invalid response format"
                            }
                    else:
                        return {
                            "status": "error",
                            "response": f"智能体服务返回错误状态: {response.status}",
                            "error": f"HTTP {response.status}"
                        }
        except asyncio.TimeoutError:
            return {
                "status": "error",
                "response": "智能体服务响应超时",
                "error": "Request timeout"
            }
        except aiohttp.ClientError as e:
            return {
                "status": "error",
                "response": f"智能体服务连接失败: {str(e)}",
                "error": str(e)
            }
        except Exception as e:
            return {
                "status": "error",
                "response": f"处理消息时发生错误: {str(e)}",
                "error": str(e)
            }
    
    def check_agent_health(self) -> bool:
        """检查智能体服务是否可用"""
        try:
            health_url = f"{self.base_url}/health"
            response = requests.get(health_url, timeout=5)
            return response.status_code == 200
        except:
            return False