# DOCUMENT 2: LangGraph Fundamentals

## Overview

LangGraph is a framework for building stateful, multi-step agentic applications using a graph-based execution model. It models agent workflows as directed graphs where nodes represent discrete computation units (LLM calls, tool executions, decision logic) and edges define the control flow between them. LangGraph is built on top of LangChain and is designed specifically for agents that require persistent state, conditional branching, and human oversight.

## Why It Matters

Linear chain-based workflows break down when agents need to loop, branch conditionally, or maintain state across multiple execution steps. LangGraph provides a structured way to define complex agentic control flow as a graph, making it possible to build production-grade agents with predictable execution paths, inspectable state, and support for human-in-the-loop interventions.

## Core Concepts

- **State**: A typed data structure (typically a TypedDict or Pydantic model) that is passed between nodes and accumulates data across the graph execution. State is the single source of truth for the current execution context.
- **Node**: A callable function or runnable that receives the current state, performs computation, and returns an updated state or state delta.
- **Edge**: A connection between nodes that defines execution order. Edges can be unconditional (always proceed to the next node) or conditional (route based on state values).
- **Conditional Edge**: A routing function that inspects state and returns the name of the next node to execute, enabling branching and looping.
- **Graph**: The complete workflow definition composed of nodes and edges, compiled into an executable runnable.
- **Checkpointer**: A persistence backend (e.g., SQLite, PostgreSQL) that saves state at each node execution, enabling resumability and fault tolerance.

## How It Works (Step-by-Step)

1. Define a state schema that represents all data the graph needs to track.
2. Define nodes as Python functions that accept state and return state updates.
3. Define edges connecting nodes, including conditional edges for routing logic.
4. Add an entry point (the starting node) and terminal nodes.
5. Compile the graph into a runnable with an optional checkpointer for persistence.
6. Invoke the graph with an initial state; LangGraph manages execution flow automatically.
7. After each node executes, state is updated and the next node is determined by edge logic.
8. Execution continues until a terminal node is reached or an interrupt is triggered.

## Architecture / Flow

- Graph definition phase: nodes registered, edges declared, entry/exit points set
- Compilation phase: graph validated, execution plan prepared, checkpointer attached
- Invocation: initial state passed to entry node
- Node execution: node function runs, returns state delta
- State merge: delta merged into current state using reducers (default: overwrite; custom: append)
- Edge resolution: conditional or unconditional edge determines next node
- Checkpoint: state snapshot saved to persistence backend (if configured)
- Loop or terminate: cycle continues until END node reached or interrupt fired
- Output: final state returned to caller

## Memory and State Transitions

LangGraph distinguishes between two types of memory. **Short-term memory** is the current state object that exists within a single graph invocation and accumulates data as nodes execute. **Long-term memory** is managed through the checkpointer, which persists state across invocations using a thread ID, enabling multi-turn conversations and resumable workflows.

State reducers control how partial updates from nodes are merged. The default reducer overwrites existing fields. A custom reducer (e.g., `add_messages`) can append to lists rather than replace them, which is the standard pattern for conversation history.

## Human-in-the-Loop Concepts

LangGraph supports pausing graph execution at designated interrupt points to wait for human input. This is implemented via the `interrupt_before` or `interrupt_after` configuration on specific nodes. When execution reaches an interrupt, the current state is persisted and the graph returns control to the caller. The caller can inspect the state, modify it if needed, and resume execution by calling the graph again with the same thread ID. This pattern supports approval workflows, human review of agent decisions, and collaborative agent-human tasks.

## Debugging and Observability

- **LangSmith integration**: All node invocations, state transitions, and LLM calls are traced automatically when LangSmith is configured, providing a full execution trace.
- **State inspection**: At any interrupt point, the full state can be read and logged for debugging.
- **Graph visualization**: LangGraph can render the graph structure as a diagram, helping developers verify topology before execution.
- **Replay**: With a checkpointer, any previous state can be loaded and execution replayed from that point, enabling reproducible debugging.
- **Stream mode**: LangGraph supports streaming outputs from individual nodes, enabling real-time observability during execution.

## Practical Example

**Workflow**: A customer support agent that classifies a ticket, routes it to a specialist sub-agent, and requires human approval before sending a response.

- **State**: `{messages, ticket_category, draft_response, approved}`
- **Node: classify**: LLM call that reads the ticket and sets `ticket_category`
- **Conditional Edge**: routes to `billing_agent` or `technical_agent` based on category
- **Node: billing_agent / technical_agent**: specialist LLM generates `draft_response`
- **Interrupt before: send_response**: execution pauses, human reviews `draft_response`
- **Node: send_response**: sends the approved response via email API

## Advantages

- Explicit graph structure makes complex agent logic auditable and maintainable
- Persistent state enables multi-turn and multi-session workflows
- Human-in-the-loop is a first-class pattern, not an afterthought
- Conditional edges support dynamic routing without custom orchestration code
- Checkpointing provides fault tolerance and resumability at no extra implementation cost

## Limitations

- More verbose than simple chain-based workflows for straightforward tasks
- Requires careful state schema design; poorly designed state creates debugging complexity
- Execution is single-threaded by default; parallel node execution requires explicit fan-out patterns
- LangChain dependency adds framework overhead
- Graph topology errors (cycles without terminals, unreachable nodes) can cause silent failures if not validated

## When to Use

- Multi-step agents with branching logic and loops
- Workflows requiring persistent state across multiple user interactions
- Human-in-the-loop systems needing controlled pause and resume
- Production agents where observability and traceability are required
- Multi-agent systems where sub-graphs can be composed into parent graphs

## When NOT to Use

- Simple single-turn LLM calls or basic retrieval pipelines
- Workflows with entirely linear, unconditional execution paths
- Prototyping phases where the added structure slows development
- Applications where LangChain dependency conflicts with existing stack choices

## Key Takeaways

- LangGraph models agent workflows as directed graphs of nodes and edges
- State is the shared data structure passed through and updated by every node
- Conditional edges enable dynamic routing based on state values
- Checkpointers persist state for resumability and multi-turn support
- Human-in-the-loop is implemented via interrupt points that pause execution
- LangSmith provides full execution tracing for production observability
