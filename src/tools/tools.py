"""
tools.py

Defines and configures the external tools and capabilities
available for the AI agent to utilize during task execution.
"""
from langchain.tools import tool
from src.rag.rag import main_rag_pipeline
from langgraph.types import interrupt
from langchain_mcp_adapters.client import MultiServerMCPClient
import asyncio,threading

# Dedicated async loop for backend tasks
_ASYNC_LOOP = asyncio.new_event_loop()
_ASYNC_THREAD = threading.Thread(target=_ASYNC_LOOP.run_forever, daemon=True)
_ASYNC_THREAD.start()


def _submit_async(coro):
    return asyncio.run_coroutine_threadsafe(coro, _ASYNC_LOOP)


def run_async(coro):
    return _submit_async(coro).result()


clinet=MultiServerMCPClient(
    {
        "mcp-server": {
            "url": "http://localhost:8000/mcp",
            "transport": "streamable_http",
        }
    }
)

def load_mcp_tools():
    try:
        tools = run_async(clinet.get_tools())
        return tools
    except Exception as e:
        print("❌ MCP ERROR:", e)
        return []

mcp_tools = load_mcp_tools()

@tool
def rag_tool(query:str)->str:
    """
    A tool that utilizes a Retrieval-Augmented Generation (RAG) retriever
    to fetch relevant information based on a query.

    Args:
        query (str): The input query for which relevant information is to be retrieved.

    Returns:
        str: The retrieved information relevant to the query.
    """
    decision=interrupt(f"Do you want to use the rag_tool for retrieving this query?\n\nQuery: {query}\n\nType 'yes' or 'no'")

    if not (isinstance(decision, str) and decision.lower() == "yes"):
        return {
            "query": query,
            "context": [],
            "metadata": [],
            "used_rag": False
        }
    else:
        retriever = main_rag_pipeline()
        results = retriever.invoke(query)
        context= [doc.page_content for doc in results]
        metadata= [doc.metadata for doc in results]

        return{
            'query':query,
            'context':context,
            'metadata':metadata,
            "used_rag": True
        }
    
# Aggregate all tools into a single list for the agent to utilize
tools=[rag_tool,*mcp_tools]