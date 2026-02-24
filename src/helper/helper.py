"""
Helper functions for the Agentic AI Research Assistant project.
"""


async def _collect_stream(stream) -> tuple[str, set]:
    """
    Consume a LangGraph message stream and return
    (accumulated_text, set_of_tool_names).
    """
    text = ""
    tool_names = set()

    async for message_chunk, metadata in stream:
        if metadata.get("langgraph_node") == "chat_node":
            # Collect tool-call announcements
            if hasattr(message_chunk, "tool_calls") and message_chunk.tool_calls:
                for tc in message_chunk.tool_calls:
                    name = tc.get("name")
                    if name:
                        tool_names.add(name)

            # Collect content text
            if message_chunk.content:
                content = message_chunk.content
                if isinstance(content, list):
                    for part in content:
                        if isinstance(part, dict) and part.get("type") == "text":
                            text += part.get("text", "")
                        elif isinstance(part, str):
                            text += part
                else:
                    text += content

    return text, tool_names



