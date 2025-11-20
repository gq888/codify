from __future__ import annotations

from fastapi import FastAPI, HTTPException
from langchain_core.messages import HumanMessage
from pydantic import BaseModel

from .config import ConfigError, get_settings
from .graph import create_graph

settings = get_settings()
graph = create_graph(settings)


class ChatRequest(BaseModel):
    input: str


class ChatResponse(BaseModel):
    output: str


app = FastAPI(
    title="LangGraph Qwen Assistant",
    description="基于 LangGraph 与 Qwen/Qwen3-8B 的对话智能体服务。",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/graph/invoke", response_model=ChatResponse)
def invoke_graph(request: ChatRequest) -> ChatResponse:
    try:
        state = {"messages": [HumanMessage(content=request.input)]}
        result = graph.invoke(state)
        messages = result.get("messages") or []
        if not messages:
            raise RuntimeError("模型没有返回任何内容")
        final_message = messages[-1]
        content = getattr(final_message, "content", None)
        if not content:
            raise RuntimeError("模型返回内容为空")
        return ChatResponse(output=content)
    except ConfigError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理请求失败：{e}")
