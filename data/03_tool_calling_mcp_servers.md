# DOCUMENT 3: Tool Calling and MCP Servers

## Overview

Tool calling (also called function calling) is a mechanism that allows a language model to request execution of predefined functions during inference. Instead of generating a final text response, the model outputs a structured specification of which tool to invoke and with what parameters. An external runtime executes the tool and returns the result, which is then fed back to the model. The Model Context Protocol (MCP) is an open standard that defines a structured client-server architecture for exposing tools, resources, and prompts to LLM-based applications.

## Why It Matters

LLMs are stateless text processors with a fixed knowledge cutoff. Tool calling bridges the gap between language understanding and real-world action. It enables agents to read live data, write to systems, perform calculations, run code, and interact with APIs — tasks that are impossible through text generation alone. MCP standardizes how these capabilities are exposed, enabling reusable, interoperable tool servers that any compatible client can consume.

## Core Concepts

### Tool Calling

- **Tool Schema**: A structured definition (typically JSON Schema) describing a tool's name, description, and parameter types. This schema is passed to the LLM as part of the prompt or system configuration.
- **Tool Call**: A structured output from the LLM specifying the tool name and argument values. Modern LLMs produce this as native structured output rather than embedded text.
- **Tool Result**: The data returned by the tool executor after running the specified function, formatted and returned to the LLM as a new message.
- **Tool Registry**: The set of all tools available to an agent in a given session, each with its schema registered.

### MCP (Model Context Protocol)

- **MCP Server**: A process that exposes capabilities (tools, resources, prompts) through a standardized protocol. Servers are language-agnostic and can be implemented in any runtime.
- **MCP Client**: The agent or application that connects to one or more MCP servers, discovers available capabilities, and invokes them on behalf of the LLM.
- **Transport Layer**: MCP supports multiple transport mechanisms including stdio (subprocess communication) and HTTP with Server-Sent Events (SSE).
- **Resources**: Read-only data sources exposed by an MCP server (e.g., file contents, database records) that the LLM can retrieve.
- **Prompts**: Reusable prompt templates exposed by the server that can be rendered with dynamic arguments.

## How It Works (Step-by-Step)

1. The developer defines tools with names, descriptions, and parameter schemas.
2. Tool schemas are included in the LLM API request alongside the user message.
3. The LLM processes the request and decides whether to call a tool or respond directly.
4. If a tool is needed, the LLM outputs a tool call object specifying the tool name and arguments.
5. The client runtime intercepts this output and routes it to the appropriate tool executor.
6. The tool executes (e.g., queries a database, calls an API) and returns a result.
7. The result is formatted as a tool result message and appended to the conversation.
8. The LLM is invoked again with the updated conversation, now including the tool result.
9. The model either calls another tool or generates a final response.

## MCP Architecture and Client-Server Interaction

MCP defines a clear separation between the client (the agent application) and the server (the capability provider).

**Server responsibilities**:
- Exposing a `tools/list` endpoint that describes available tools with their schemas
- Implementing a `tools/call` endpoint that accepts tool name and arguments and returns results
- Optionally exposing `resources/list`, `resources/read`, and `prompts/list` endpoints

**Client responsibilities**:
- Establishing a connection to one or more MCP servers at startup
- Fetching the tool list and registering schemas with the LLM
- Intercepting LLM tool call outputs and routing them to the appropriate server
- Returning tool results to the LLM in the correct message format

**Communication flow**:
- Client spawns or connects to server (stdio subprocess or HTTP endpoint)
- Client sends `initialize` request; server responds with capabilities
- Client fetches `tools/list`; server returns tool schemas
- Schemas are injected into LLM context
- On tool call: client sends `tools/call` with tool name and arguments to server
- Server executes and returns result; client forwards to LLM

## Practical Examples

**Example 1: Direct Tool Calling (OpenAI/Anthropic API)**

A developer defines a `get_weather` tool with parameters `city` (string) and `unit` (enum: celsius/fahrenheit). The tool schema is passed to the API. The LLM, when asked "What's the weather in Tokyo?", outputs: `{"name": "get_weather", "arguments": {"city": "Tokyo", "unit": "celsius"}}`. The client calls the weather API and returns the result to the model.

**Example 2: MCP Server for File System Access**

An MCP server exposes tools: `read_file(path)`, `write_file(path, content)`, `list_directory(path)`. A coding agent connects to this server, receives the tool schemas, and can now instruct the server to read source files, modify them, and list project directories — all via standardized MCP protocol calls without the agent needing to know the server's implementation details.

## Advantages

- Tool calling decouples LLM reasoning from execution, enabling real-world actions
- MCP enables reusable tool servers that work across any compatible client or framework
- Structured tool schemas enforce parameter validation before execution
- Multiple MCP servers can be connected simultaneously, composing capabilities
- Tool servers can be developed, tested, and deployed independently of the agent

## Limitations

- LLMs can hallucinate tool names or produce malformed argument structures
- Each tool call adds at least one additional LLM inference round-trip
- MCP server failures must be handled gracefully by the client
- Tool schemas must be carefully written; vague descriptions lead to misuse by the model
- Security boundaries between client and server must be explicitly designed; MCP does not enforce authorization

## When to Use

- Any agent that needs to interact with external systems, APIs, or data sources
- Workflows requiring code execution, calculations, or data transformation
- Systems where tool capabilities should be modular and independently deployable
- Multi-agent systems where specialized servers expose domain-specific capabilities
- Production systems where tool behavior needs to be versioned and tested independently

## When NOT to Use

- Simple single-turn LLM tasks with no need for external data
- Prototypes where the overhead of defining schemas and implementing servers is disproportionate
- Scenarios where all required information fits within the LLM's training knowledge
- Systems with strict latency requirements that cannot tolerate additional round-trips

## Key Takeaways

- Tool calling enables LLMs to trigger external function execution during inference
- The LLM outputs a structured tool call; the client executes it and returns the result
- MCP is an open protocol standardizing how tools, resources, and prompts are exposed to agents
- MCP separates capability providers (servers) from consumers (clients), enabling reusability
- Tool schemas (JSON Schema) are the contract between the LLM and the execution layer
- Security, error handling, and latency must be explicitly addressed in tool-calling system design
