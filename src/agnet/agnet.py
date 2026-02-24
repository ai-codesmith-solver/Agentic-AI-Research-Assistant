"""
agnet.py

Provides initialization and configuration for the AI agent framework
using LangChain, setting up the core agent functionalities.
"""
from langgraph.graph import StateGraph,START
from src.tools.tools import tools
from langgraph.prebuilt import ToolNode, tools_condition
from src.llm.llm import get_llm
from src.state.state import State
from src.memory.memory import meomry_svaer
from src.prompt.prompt import system_prompt


graph=StateGraph(State)

llm=get_llm()

# Bind tools to the LLM
llm_with_tools=llm.bind_tools(tools)

# Create a ToolNode with the available tools
tool_node=ToolNode(tools) 

# Define the chat node that processes user messages and generates responses
async def chat_node(state:State)->State:
    messages=state["messages"]
    
    # Get the last message which is the user query
    user_query = messages[-1].content if messages else ""

    # Prepare chat history for the prompt (last 5 messages)
    chat_history = "\n".join([f"{msg.type}: {msg.content}" for msg in messages[-6:-1]]) if len(messages) > 1 else ""
    
    # Format the prompt using the template
    # Since system_prompt is a PromptTemplate with input_variable "message"
    formatted_prompt = await system_prompt.ainvoke({"message": user_query, "chat_history": chat_history})
    
    response=await llm_with_tools.ainvoke(formatted_prompt)
    return {"messages":[response]}

#checkpointer
checkpointer=meomry_svaer

# Define the graph structure
graph.add_node("chat_node",chat_node)
graph.add_node("tools",tool_node)

# Define edges and conditions
graph.add_edge(START,"chat_node")
graph.add_conditional_edges("chat_node",tools_condition)
graph.add_edge("tools","chat_node")

agent = graph.compile(checkpointer=checkpointer)
