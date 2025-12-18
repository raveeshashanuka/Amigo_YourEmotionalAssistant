from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langchain_core.runnables import Runnable
from langsmith import Client
from mem0 import Memory
from ..config import get_settings
from .matching_service import matching_agent
from .chat_service import chat_agent
from .call_service import call_agent
from .moderator_service import moderator_agent

settings = get_settings()
Client(api_key=settings.LANGCHAIN_API_KEY)  # For tracing

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    user_id: str
    mode: str
    input: dict
    memory: dict

memory = Memory(api_key=settings.MEM0_API_KEY)  # Or local

def input_parser(state: AgentState) -> AgentState:
    # Parse intent (use LLM if needed, but simple here)
    intent = state["input"].get("intent", "chat")
    state["mode"] = intent
    return state

# Define graph
graph = StateGraph(AgentState)
graph.add_node("parser", input_parser)
graph.add_node("matching", matching_agent)
graph.add_node("chat", chat_agent)
graph.add_node("call", call_agent)
graph.add_node("moderator", moderator_agent)

graph.set_entry_point("parser")
graph.add_conditional_edges(
    "parser",
    lambda state: state["mode"],
    {"match": "matching", "chat": "chat", "call": "call"}
)
graph.add_edge("matching", "moderator")
graph.add_edge("chat", "moderator")
graph.add_edge("call", "moderator")
graph.add_edge("moderator", END)

orchestrator_graph: Runnable = graph.compile()