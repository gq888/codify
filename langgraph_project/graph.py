from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from .config import Settings
from .tools.weather import get_weather
from .tools.browser_js import browser_eval_js


class ChatState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


def create_graph(settings: Settings):
    """Create and compile the LangGraph graph for the Qwen assistant with tools."""
    tools = [get_weather, browser_eval_js]

    llm = ChatOpenAI(
        model=settings.model,
        temperature=settings.openai_temperature,
        max_tokens=settings.max_tokens,
        base_url=settings.openai_base_url,
        api_key=settings.openai_api_key,
    )
    llm_with_tools = llm.bind_tools(tools)

    def assistant(state: ChatState) -> ChatState:
        result = llm_with_tools.invoke(state["messages"])
        return {"messages": [result]}

    tool_node = ToolNode(tools)

    builder = StateGraph(ChatState)
    builder.add_node("assistant", assistant)
    builder.add_node("tools", tool_node)
    builder.set_entry_point("assistant")
    builder.add_conditional_edges(
        "assistant",
        tools_condition,
        {"tools": "tools", "__end__": END},
    )
    builder.add_edge("tools", "assistant")

    return builder.compile()
