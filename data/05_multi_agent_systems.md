# DOCUMENT 5: Multi-Agent Systems and Agent Communication

## Overview

A multi-agent system (MAS) is an architecture where multiple AI agents collaborate to complete tasks that are too complex, too broad, or too specialized for a single agent to handle effectively. Each agent is an autonomous unit with its own LLM, tools, memory, and execution loop. Agents communicate by passing messages, delegating sub-tasks, and sharing results. Multi-agent systems enable parallelism, specialization, and scalability in agentic workflows.

## Why It Matters

Single-agent systems face practical limits: context window constraints cap how much information one agent can process simultaneously, a single LLM is rarely optimal across all subtasks, and sequential execution is slow for tasks that could run in parallel. Multi-agent architectures distribute cognitive and computational load across specialized agents, enabling more capable, efficient, and maintainable systems.

## Core Concepts

- **Planner Agent (Orchestrator)**: The coordinating agent responsible for decomposing a high-level goal into subtasks, assigning those subtasks to appropriate worker agents, and synthesizing their outputs into a final result.
- **Worker Agent (Executor)**: A specialized agent that receives a specific subtask, executes it using its tools and capabilities, and returns a result to the orchestrator.
- **Agent Communication**: The mechanism by which agents pass information to each other. This can be structured (typed message schemas) or unstructured (natural language).
- **Task Delegation**: The process by which an orchestrator assigns a bounded unit of work to a worker agent, including context, constraints, and expected output format.
- **Shared State**: A common data store (e.g., a database, shared memory object, or message queue) that multiple agents can read from and write to, enabling coordination without direct message passing.
- **Agent Registry**: A directory of available agents, their capabilities, and their interfaces, used by orchestrators to select the appropriate agent for a given subtask.

## Planner vs. Worker Agents

**Planner agents** operate at the strategic level. They receive a high-level objective, reason about how to decompose it, maintain a plan across multiple steps, and decide when the task is complete. Planner agents typically have access to an agent registry or tool that lets them invoke worker agents. They synthesize outputs from workers into coherent final results.

**Worker agents** operate at the tactical level. They receive a specific, bounded instruction with sufficient context, execute it using their specialized tools, and return a structured result. Workers are typically stateless with respect to the broader task — they complete their assigned subtask without awareness of the overall goal.

This separation of concerns allows each layer to be optimized independently. A planner might use a high-capability LLM (e.g., GPT-4o, Claude Sonnet) for complex reasoning, while workers use faster, cheaper models appropriate for narrower tasks.

## Coordination Patterns

**Hierarchical (Supervisor)**:  A single orchestrator delegates to workers and aggregates results. The orchestrator maintains full context of the task plan. Workers execute independently and return results. This is the most common pattern for structured, predictable workflows.

**Sequential pipeline**: Agents are arranged in a chain where the output of one agent becomes the input of the next. Each agent performs a transformation step. Simple to implement and debug, but offers no parallelism.

**Parallel fan-out**: The orchestrator dispatches multiple independent subtasks to multiple workers simultaneously. Workers execute concurrently. The orchestrator waits for all results and aggregates. Maximizes throughput for decomposable tasks.

**Peer-to-peer**: Agents communicate directly with each other without a central orchestrator. Each agent can delegate to others based on task requirements. More flexible but harder to debug and control.

**Debate / critique**: Multiple agents independently produce outputs on the same task, then critique each other's outputs. A final agent synthesizes the critiques into a refined result. Used to improve output quality on high-stakes tasks.

## Message Passing

Agent communication messages should include: the task description with sufficient context, the required output format, any constraints (time, format, scope), and the identity of the sender for accountability. Structured message formats (e.g., JSON schemas, Pydantic models) are preferred over plain text to enable programmatic parsing and validation. In LangGraph-based systems, message passing is implemented through state updates — an orchestrator writes a task to state, a worker node reads it, executes, and writes a result back.

In distributed systems, message queues (e.g., Redis, RabbitMQ) or pub/sub systems provide asynchronous communication between agents, decoupling them from each other's execution timing.

## Task Delegation

Effective task delegation requires four elements: a clear task description specifying what is required, sufficient context so the worker does not need to request additional information, output format specification so results can be automatically parsed, and termination criteria so the worker knows when it is done. Ambiguous delegation is the primary cause of worker agent failure. Orchestrators should use structured delegation templates and validate worker outputs against expected schemas before proceeding.

## Practical Example

**Task**: "Produce a competitive analysis report for our product launch."

- **Orchestrator**: Decomposes the task into: (1) market research, (2) competitor feature analysis, (3) pricing analysis, (4) SWOT synthesis.
- **Research Agent**: Uses web search tools to gather market data and competitor information.
- **Analysis Agent**: Receives research results and performs structured feature comparison.
- **Pricing Agent**: Retrieves pricing data from competitor websites and APIs.
- **Synthesis Agent**: Receives all three outputs and generates a formatted SWOT analysis and executive summary.
- **Orchestrator**: Reviews synthesis output, validates completeness, and returns the final report.

Each agent operates within its specialized domain. The orchestrator maintains task state and ensures all dependencies are resolved before synthesis begins.

## Advantages

- Specialization: each agent is optimized for its specific task domain
- Parallelism: independent subtasks execute concurrently, reducing total latency
- Scalability: additional worker agents can be added to handle increased load
- Fault isolation: failure of one worker does not necessarily cascade to others
- Maintainability: each agent can be updated, tested, and replaced independently

## Limitations

- Orchestration complexity grows with the number of agents and interdependencies
- Communication overhead: inter-agent message passing adds latency
- Debugging is harder when failures occur inside a sub-agent several layers deep
- Token costs increase because each agent requires its own LLM calls with context
- Shared state management requires careful design to prevent race conditions or stale reads
- Orchestrators must handle partial failures, retries, and timeouts explicitly

## When to Use

- Tasks too broad or complex for a single agent's context window
- Workflows with clearly separable subtasks that can execute in parallel
- Systems requiring specialized agents for different domains (research, coding, writing, analysis)
- Production pipelines where fault isolation and independent scaling are required
- Tasks where quality improves through multi-agent review or critique patterns

## When NOT to Use

- Simple, well-scoped tasks a single agent can complete in one or few steps
- Situations where added latency and cost of multi-agent coordination outweigh benefits
- Early-stage prototypes where simplicity is more important than scalability
- Tasks where the subtasks are highly interdependent and cannot be parallelized

## Key Takeaways

- Multi-agent systems distribute complex tasks across specialized, autonomous agents
- Orchestrator agents plan and delegate; worker agents execute bounded subtasks
- Coordination patterns include hierarchical, sequential, parallel, and peer-to-peer topologies
- Structured message passing with explicit output schemas is essential for reliable delegation
- Task delegation quality is the primary determinant of worker agent success
- Cost, latency, and debugging complexity all increase with system scale and must be managed deliberately
