from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages

from .config import Settings


class ChatState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


def create_graph(settings: Settings):
    """Create and compile the LangGraph graph for the Qwen assistant."""
    llm = ChatOpenAI(
        model=settings.model,
        temperature=settings.openai_temperature,
        max_tokens=settings.max_tokens,
        base_url=settings.openai_base_url,
        api_key=settings.openai_api_key,
    )

    def call_llm(state: ChatState) -> ChatState:
        result = llm.invoke(state["messages"])
        return {"messages": [result]}

    builder = StateGraph(ChatState)
    builder.add_node("assistant", call_llm)
    builder.set_entry_point("assistant")
    builder.add_edge("assistant", END)

    return builder.compile()
