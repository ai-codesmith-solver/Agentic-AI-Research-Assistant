"""
memory.py

Manages memory persistence for the AI agent using LangGraph's MemorySaver,
allowing the agent to maintain state and context across interactions.
"""
from langgraph.checkpoint.memory import MemorySaver

meomry_svaer = MemorySaver()