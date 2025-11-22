from __future__ import annotations

import argparse
import logging
import sys
import asyncio
import json
from typing import NoReturn

from fastapi.encoders import jsonable_encoder
from langchain_core.messages import HumanMessage

from .config import ConfigError, get_settings
from .graph import create_graph


logger = logging.getLogger(__name__)


def _run_health_check() -> int:
    """Quick health check: only validate config, do not call the LLM."""

    try:
        _ = get_settings()
        return 0
    except ConfigError as exc:  # pragma: no cover - simple CLI wiring
        print(str(exc), file=sys.stderr)
        return 1


def _run_chat(message: str) -> int:
    """Run a single chat turn and print the final answer to stdout.

    - Reads configuration from env/.env via get_settings();
    - Builds the LangGraph graph;
    - Invokes the graph once with a single HumanMessage;
    - Prints the final message content (string) to stdout.
    """

    settings = get_settings()
    graph = create_graph(settings)

    state = {"messages": [HumanMessage(content=message)]}
    result = graph.invoke(state)

    messages = result.get("messages") or []
    if not messages:
        print("模型没有返回任何内容", file=sys.stderr)
        return 1

    final_message = messages[-1]
    content = getattr(final_message, "content", None)
    if not content:
        print("模型返回内容为空", file=sys.stderr)
        return 1

    # Only the final answer is printed to stdout, logs go to stderr.
    if isinstance(content, str):
        print(content)
    else:
        # Fallback: best-effort string conversion
        print(str(content))
    return 0


async def _stream_events_once(message: str) -> int:
    """Stream full LangGraph events as JSON lines to stdout.

    This mirrors the /graph/events WebSocket endpoint behaviour, but writes
    each event as a single JSON line to stdout.
    """

    settings = get_settings()
    graph = create_graph(settings)

    state = {"messages": [HumanMessage(content=message)]}
    async for event in graph.astream_events(state, version="v2"):
        print(json.dumps(jsonable_encoder(event), ensure_ascii=False), flush=True)

    return 0


def _run_stream_events(message: str) -> int:
    """Sync wrapper around _stream_events_once for CLI usage."""

    return asyncio.run(_stream_events_once(message))


def main(argv: list[str] | None = None) -> NoReturn:
    parser = argparse.ArgumentParser(
        description="LangGraph Qwen assistant CLI entry point",
    )
    parser.add_argument(
        "message",
        nargs="?",
        help="用户输入的自然语言消息（必填）",
    )
    parser.add_argument(
        "--health-check",
        action="store_true",
        help="仅检查配置是否正确，不调用模型",
    )
    parser.add_argument(
        "--stream-events",
        action="store_true",
        help="使用 graph.astream_events 将完整事件流以 JSON 行输出到 stdout",
    )

    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] %(name)s - %(message)s",
        stream=sys.stderr,
    )

    if args.health_check:
        code = _run_health_check()
        raise SystemExit(code)

    if not args.message:
        print("缺少 message 参数", file=sys.stderr)
        raise SystemExit(1)

    try:
        if args.stream_events:
            code = _run_stream_events(args.message)
        else:
            code = _run_chat(args.message)
    except Exception as exc:  # noqa: BLE001
        logger.exception("运行 LangGraph CLI 失败: %s", exc)
        print(f"处理消息失败: {exc}", file=sys.stderr)
        code = 1

    raise SystemExit(code)


if __name__ == "__main__":  # pragma: no cover - CLI entry
    main()
