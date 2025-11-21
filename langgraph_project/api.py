from __future__ import annotations

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.encoders import jsonable_encoder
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


@app.websocket("/graph/events")
async def stream_graph_events(websocket: WebSocket) -> None:
    """WebSocket 端点：按事件流实时推送 LangGraph 每个节点的执行信息。

    客户端应首先发送一条 JSON 消息：{"input": "用户问题"}。
    服务器将通过 graph.astream_events 依次发送事件字典，
    每个事件都包含 event/name/metadata/data 等字段，可用于还原每个 node 的思考过程。
    """

    await websocket.accept()
    try:
        payload = await websocket.receive_json()
        user_input = payload.get("input")
        if not isinstance(user_input, str) or not user_input.strip():
            await websocket.send_json({"event": "error", "error": "input 字段不能为空字符串"})
            await websocket.close(code=1003)
            return

        state = {"messages": [HumanMessage(content=user_input)]}

        async for event in graph.astream_events(state, version="v2"):
            # 使用 jsonable_encoder 将 LangChain 消息等对象转换为可序列化结构
            await websocket.send_json(jsonable_encoder(event))

    except WebSocketDisconnect:
        # 客户端主动断开连接，忽略
        return
    except Exception as exc:  # noqa: BLE001
        await websocket.send_json({"event": "error", "error": f"服务器内部错误：{exc}"})
    finally:
        try:
            await websocket.close()
        except Exception:  # noqa: BLE001
            pass
