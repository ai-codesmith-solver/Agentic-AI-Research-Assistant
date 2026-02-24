"""
State management for the LangGraph framework.
"""

from typing import TypedDict
from langgraph.graph.message import add_messages,Annotated
from langchain_core.messages import BaseMessage

class State(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]