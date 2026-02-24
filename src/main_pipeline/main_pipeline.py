"""
main_pipeline.py

Provides the core async function `run_agent_pipeline` that sends a user query
through the LangGraph agent, collects the streamed AI response and metadata
(tools used, retrieved documents), handles HITL interrupts automatically,
and returns a structured result ready for the API layer.
"""

from src.agnet.agnet import agent
from langgraph.types import Command
from src.helper.helper import _collect_stream
from dotenv import load_dotenv

load_dotenv()

async def run_agent_pipeline(query: str, thread_id: str) -> dict:
    """
    Run the LangGraph agent pipeline for a given user query and return
    the AI response along with source/tool information.

    Args:
        query (str): The user's question or statement.
        thread_id (int): Conversation thread ID for memory persistence. Default is 1.

    Returns:
        dict: {
            "response": str          — The full AI-generated text response,
            "tools_used": list[str]  — Names of tools invoked (or ["AI Generated Response"]),
            "retrieved_docs": list   — RAG metadata if rag_tool was used, otherwise []
        }
    """

    initial_state = {
        "messages": [("user", query)]
    }

    config = {"configurable": {"thread_id": thread_id}}

    # Accumulators
    full_response = ""
    tools_used = set()
    retrieved_docs = []

    # ── Stream the initial agent run ──────────────────────────────────
    stream = agent.astream(initial_state, config=config, stream_mode="messages")
    response_chunk, tool_names = await _collect_stream(stream)
    full_response += response_chunk
    tools_used.update(tool_names)

    # ── Handle HITL interrupts iteratively ────────────────────────────
    while True:
        state = await agent.aget_state(config)

        # Graph finished — no more nodes to execute
        if not state.next:
            break

        # There are interrupts waiting for human feedback
        if state.tasks and state.tasks[0].interrupts:
            # Auto-approve for API mode (no interactive stdin)
            resume_stream = agent.astream(
                Command(resume="yes"), config=config, stream_mode="messages"
            )
            chunk, names = await _collect_stream(resume_stream)
            full_response += chunk
            tools_used.update(names)
        else:
            # Paused but no interrupt (e.g. breakpoint) — stop
            break

    # ── Extract retrieved docs from tool messages ─────────────────────
    import json

    final_state = await agent.aget_state(config)
    for msg in final_state.values.get("messages", []):
        # ToolMessage from the rag_tool contains context & metadata
        if hasattr(msg, "name") and msg.name == "rag_tool":
            try:
                content = msg.content
                # LangGraph serializes tool results as JSON strings
                if isinstance(content, str):
                    content = json.loads(content)
                if isinstance(content, dict) and content.get("used_rag"):
                    contexts = content.get("context", [])
                    metadatas = content.get("metadata", [])
                    # Combine source + context into structured entries
                    for i, ctx in enumerate(contexts):
                        source = metadatas[i].get("source", "Unknown") if i < len(metadatas) else "Unknown"
                        retrieved_docs.append({
                            "source": source,
                            "content": ctx
                        })
            except (json.JSONDecodeError, TypeError, KeyError):
                pass

    # ── Build the final result ────────────────────────────────────────
    tools_list = sorted(tools_used) if tools_used else ["AI Generated Response"]

    return {
        "response": full_response.strip(),
        "tools_used": tools_list,
        "retrieved_docs": retrieved_docs,
    }



