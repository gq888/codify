import requests
import json
import os
import sys
from typing import Dict, Any
try:
    from .config import AGENT_SERVICE_URL, CHAIN_INVOKE_ENDPOINT
except ImportError:
    from config import AGENT_SERVICE_URL, CHAIN_INVOKE_ENDPOINT
import asyncio

class AgentService:
    def __init__(self):
        self.base_url = AGENT_SERVICE_URL
        self.chain_endpoint = CHAIN_INVOKE_ENDPOINT
        self.timeout = 30  # 30秒超时
        # 项目根目录，用于从后端服务中定位 langgraph_project 包
        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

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
        """通过本地 Python 脚本调用 LangGraph 智能体。

        重构后：不再通过 WebSocket 连接 LangGraph 服务，而是：
        - 使用 subprocess 调用 `python -m langgraph_project.cli <message>`；
        - 从脚本的 stdout 读取最终回复；
        - 保持与原先相同的返回结构：{"status": "success"|"error", "response": str, "error": Optional[str]}。
        """

        if not message.strip():
            return {
                "status": "error",
                "response": "消息内容不能为空",
                "error": "empty_message",
            }

        cmd = [
            sys.executable,
            "-m",
            "langgraph_project.cli",
            message,
        ]

        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=self.project_root,
            )

            try:
                stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=self.timeout)
            except asyncio.TimeoutError:
                proc.kill()
                return {
                    "status": "error",
                    "response": "智能体脚本执行超时",
                    "error": "script_timeout",
                }

            if proc.returncode != 0:
                error_text = stderr.decode("utf-8", errors="ignore").strip()
                if not error_text:
                    error_text = f"脚本返回非零退出码: {proc.returncode}"
                return {
                    "status": "error",
                    "response": f"智能体脚本执行失败: {error_text}",
                    "error": "script_error",
                }

            answer = stdout.decode("utf-8", errors="ignore").strip()
            if not answer:
                return {
                    "status": "error",
                    "response": "智能体脚本未返回任何内容",
                    "error": "empty_output",
                }

            return {
                "status": "success",
                "response": answer,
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