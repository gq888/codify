import requests
import json
from typing import Dict, Any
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

    def _build_ws_url(self) -> str:
        """根据 HTTP 基础地址构造 WebSocket 地址。

        例如：http://localhost:8003 -> ws://localhost:8003/graph/events
        """

        base = self.base_url.rstrip("/")
        if base.startswith("https://"):
            scheme = "wss://"
            host = base[len("https://") :]
        elif base.startswith("http://"):
            scheme = "ws://"
            host = base[len("http://") :]
        else:
            # 回退：认为是 host:port 形式
            scheme = "ws://"
            host = base
        return f"{scheme}{host}/graph/events"

    async def send_message(self, message: str) -> Dict[str, Any]:
        """通过 WebSocket 长连接与 LangGraph 智能体交互。

        - 使用 /graph/events WebSocket 端点获取完整事件流；
        - 在控制台实时打印每个 node 节点的推理/思考内容；
        - 聚合 on_chain_end 事件中的最终回复，保持与原接口兼容的返回结构。
        """

        ws_url = self._build_ws_url()
        payload = {"input": message}

        print(f"建立 WebSocket 连接到: {ws_url}")
        print(f"发送初始负载: {payload}")

        final_answer: str | None = None

        try:
            async with aiohttp.ClientSession() as session:
                async with session.ws_connect(ws_url, timeout=self.timeout) as ws:
                    await ws.send_json(payload)

                    async for msg in ws:
                        if msg.type == aiohttp.WSMsgType.TEXT:
                            try:
                                event = json.loads(msg.data)
                            except json.JSONDecodeError:
                                print(f"无法解析事件 JSON: {msg.data}")
                                continue

                            event_type = event.get("event")
                            name = event.get("name")
                            metadata = event.get("metadata") or {}
                            node = metadata.get("langgraph_node")

                            # 基础事件日志
                            if node:
                                print(f"[LangGraph] node={node}, event={event_type}, name={name}")
                            else:
                                print(f"[LangGraph] event={event_type}, name={name}")

                            # 打印思考内容：针对 LLM 流式输出的 chunk
                            if event_type == "on_chat_model_stream":
                                data = event.get("data") or {}
                                chunk = data.get("chunk") or {}
                                if isinstance(chunk, dict):
                                    content_piece = chunk.get("content") or ""
                                else:
                                    content_piece = str(chunk)
                                if content_piece:
                                    print(f"[LangGraph][{node or name}] 思考片段: {content_piece}")

                            # 提取最终回复：仅处理包含 messages 的最终 LangGraph on_chain_end 事件
                            if event_type == "on_chain_end":
                                data = event.get("data") or {}
                                output = data.get("output")

                                # 例如 tools_condition 的 on_chain_end 输出是字符串 "__end__"，这里需要跳过
                                if isinstance(output, dict):
                                    messages = output.get("messages") or []
                                    if messages:
                                        last_msg = messages[-1]
                                        content = last_msg.get("content")

                                        # content 可能是字符串或片段列表，这里做一次归并
                                        if isinstance(content, list):
                                            parts: list[str] = []
                                            for part in content:
                                                if isinstance(part, dict):
                                                    text = part.get("text") or part.get("content")
                                                    if isinstance(text, str):
                                                        parts.append(text)
                                                elif isinstance(part, str):
                                                    parts.append(part)
                                            content = "".join(parts)

                                        if isinstance(content, str):
                                            final_answer = content

                        elif msg.type in (
                            aiohttp.WSMsgType.CLOSE,
                            aiohttp.WSMsgType.CLOSING,
                            aiohttp.WSMsgType.CLOSED,
                        ):
                            break

            if final_answer is not None:
                return {
                    "status": "success",
                    "response": final_answer,
                }

            return {
                "status": "error",
                "response": "智能体未返回最终答案",
                "error": "missing_final_answer",
            }

        except asyncio.TimeoutError:
            return {
                "status": "error",
                "response": "智能体服务响应超时",
                "error": "Request timeout",
            }
        except aiohttp.ClientError as e:
            return {
                "status": "error",
                "response": f"智能体服务连接失败: {str(e)}",
                "error": str(e),
            }
        except Exception as e:  # noqa: BLE001
            return {
                "status": "error",
                "response": f"处理消息时发生错误: {str(e)}",
                "error": str(e),
            }
    
    def check_agent_health(self) -> bool:
        """检查智能体服务是否可用"""
        try:
            health_url = f"{self.base_url}/health"
            response = requests.get(health_url, timeout=5)
            return response.status_code == 200
        except:
            return False