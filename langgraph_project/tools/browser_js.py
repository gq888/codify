from __future__ import annotations

import logging
import os
import sys

from pydantic import BaseModel, Field
from langchain_core.tools import tool

logger = logging.getLogger(__name__)


class BrowserEvalInput(BaseModel):
    """在浏览器环境中执行任意 JavaScript 代码的输入参数。

    Attributes:
        code: 要在浏览器中执行的完整 JavaScript 源代码字符串。
    """

    code: str = Field(..., description="要在浏览器中执行的完整 JavaScript 源代码字符串")


class BrowserEvalOutput(BaseModel):
    """浏览器 JavaScript 执行结果。"""

    code: str = Field(..., description="已请求执行的 JavaScript 源代码")
    note: str = Field(..., description="执行说明或提示信息")


@tool("browser_eval_js", args_schema=BrowserEvalInput)
def browser_eval_js(code: str) -> BrowserEvalOutput:
    """使用前端浏览器环境执行 JavaScript 代码的工具。

    默认行为（BROWSER_EVAL_USE_STDIN 未开启时）：
    - 工具不会阻塞等待结果，仅返回一段说明性文本；
    - 上层系统可通过 LangGraph 事件流将 `code` 下发到浏览器，并在前端展示执行结果。

    当设置环境变量 ``BROWSER_EVAL_USE_STDIN=1`` 时：
    - 工具会在 stdout 上记录请求，然后阻塞地从 stdin 读取一行作为浏览器返回结果；
    - 读取到的整行内容（去掉换行）会被包含在 note 字段中返回。
    """

    logger.info("BrowserEval tool invoked", extra={"code_preview": code[:200]})

    use_stdin = 1 # os.getenv("BROWSER_EVAL_USE_STDIN") == "1"

    if not use_stdin:
        # 保持原有非阻塞行为，依赖外部系统通过事件流+WebSocket 完成实际执行。
        return BrowserEvalOutput(
            code=code,
            note=(
                "已请求在浏览器环境中执行上述 JavaScript 代码。"
                " 前端应通过现有 WebSocket 通道接收代码、使用 eval 执行，"
                "并将执行结果以新的对话消息或专用事件返回给智能体系统。"
            ),
        )

    # 启用基于 stdin 的结果回传模式
    try:
        # 提示性日志，避免与正式输出混淆，应由调用方自行解析 stdout/stderr。
        logger.info("Waiting for browser JS eval result from stdin")

        line = sys.stdin.readline()
        if not line:
            result_str = ""
            note = "未从 stdin 收到浏览器执行结果。"
        else:
            result_str = line.rstrip("\n")
            note = f"从 stdin 收到浏览器执行结果: {result_str}"
    except Exception as exc:  # noqa: BLE001
        logger.error("读取 stdin 失败", extra={"error": str(exc)})
        result_str = ""
        note = f"读取浏览器执行结果失败: {exc}"

    return BrowserEvalOutput(code=code, note=note)
