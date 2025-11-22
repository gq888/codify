from __future__ import annotations

import json
import logging
import os
import sys
from typing import Optional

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
    """浏览器 JavaScript 执行结果。

    Attributes:
        code: 已请求执行的 JavaScript 源代码。
        note: 执行说明或提示信息（适合直接展示给用户或用于链路调试）。
        ok: 浏览器 eval 是否执行成功（仅在基于 stdin 的结果回传模式下、且收到结构化结果时有效）。
        result: eval 成功时的结果字符串（来自前端 js_eval_result.result 字段）。
        error: eval 失败时的错误信息（来自前端 js_eval_result.error 字段）。
        logs: 浏览器在 eval 期间产生的 console 日志列表（来自前端 js_eval_result.logs 字段）。
        raw: 从 stdin 读取的原始 JSON 行，通常是前端发送的 js_eval_result 消息，便于调试或自定义解析。
    """

    code: str = Field(..., description="已请求执行的 JavaScript 源代码")
    note: str = Field(..., description="执行说明或提示信息")

    ok: Optional[bool] = Field(
        None,
        description="浏览器 eval 是否执行成功（来自 js_eval_result.ok）",
    )
    result: Optional[str] = Field(
        None,
        description="eval 成功时的结果字符串（来自 js_eval_result.result）",
    )
    error: Optional[str] = Field(
        None,
        description="eval 失败时的错误信息（来自 js_eval_result.error 字段）",
    )
    logs: Optional[str] = Field(
        None,
        description="浏览器 eval 期间的 console 日志，按行拼接后的字符串表示（来自 js_eval_result.logs）。",
    )
    raw: Optional[str] = Field(
        None,
        description="从 stdin 读取的原始 js_eval_result JSON 行，用于调试或自定义解析。",
    )


@tool("browser_eval_js", args_schema=BrowserEvalInput)
def browser_eval_js(code: str) -> BrowserEvalOutput:
    """使用前端浏览器环境执行 JavaScript 代码的工具。

    启用基于 stdin 的结果回传模式（例如设置环境变量 ``BROWSER_EVAL_USE_STDIN=1`` 并由后端将
    浏览器的 ``js_eval_result`` 消息写入子进程 stdin）时：
    - 工具会阻塞地从 stdin 读取一行文本，期望是一条 JSON 字符串；
    - 推荐的 JSON 结构为::

        {"type": "js_eval_result", "ok": true, "result": "...", "error": null}

    - 工具会解析该 JSON，并将解析结果填充到返回值的 ``ok``/``result``/``error``/``raw`` 字段中，
      同时在 ``note`` 中给出简要的人类可读说明。
    """

    logger.info("BrowserEval tool invoked", extra={"code_preview": code[:200]})

    # 启用基于 stdin 的结果回传模式
    raw_line: Optional[str] = None
    ok: Optional[bool] = None
    result_value: Optional[str] = None
    error_value: Optional[str] = None
    logs_value: Optional[str] = None

    try:
        # 提示性日志，避免与正式输出混淆，应由调用方自行解析 stdout/stderr。
        logger.info("Waiting for browser JS eval result from stdin")

        line = sys.stdin.readline()
        if not line:
            note = "未从 stdin 收到浏览器执行结果。"
        else:
            raw_line = line.rstrip("\n")
            try:
                payload = json.loads(raw_line)
            except json.JSONDecodeError:
                note = f"从 stdin 收到浏览器执行结果(非 JSON): {raw_line}"
            else:
                if payload.get("type") == "js_eval_result":
                    ok = bool(payload.get("ok"))
                    res = payload.get("result")
                    err = payload.get("error")
                    logs = payload.get("logs")

                    result_value = None if res is None else str(res)
                    error_value = None if err is None else str(err)

                    # 将 logs 规范化为多行字符串，方便模型直接阅读
                    if isinstance(logs, list):
                        lines: list[str] = []
                        for item in logs:
                            if not isinstance(item, dict):
                                try:
                                    lines.append(str(item))
                                except Exception:
                                    continue
                                continue

                            level = item.get("level") or "log"
                            msg = item.get("message")
                            if not isinstance(msg, str):
                                try:
                                    msg = json.dumps(msg, ensure_ascii=False)
                                except Exception:
                                    msg = str(msg)
                            lines.append(f"[{level}] {msg}")
                        logs_value = "\n".join(lines) if lines else None
                    elif isinstance(logs, str):
                        logs_value = logs

                    if ok:
                        note = "浏览器 eval 执行成功，具体结果见 result 字段。"
                    else:
                        note = "浏览器 eval 执行失败，错误信息见 error 字段。"
                else:
                    note = f"从 stdin 收到未知类型数据: {raw_line}"
    except Exception as exc:  # noqa: BLE001
        logger.error("读取 stdin 失败", extra={"error": str(exc)})
        note = f"读取浏览器执行结果失败: {exc}"

    return BrowserEvalOutput(
        code=code,
        note=note,
        ok=ok,
        result=result_value,
        error=error_value,
        logs=logs_value,
        raw=raw_line,
    )
