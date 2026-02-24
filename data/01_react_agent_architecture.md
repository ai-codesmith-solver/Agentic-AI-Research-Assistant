# DOCUMENT 1: ReAct Agent Architecture

## Overview

ReAct (Reasoning + Acting) is an agent architecture pattern where a language model interleaves explicit reasoning steps with actions taken in the environment. The model generates a thought about what to do, executes an action (such as calling a tool), observes the result, and then reasons again based on that observation. This cycle repeats until the agent reaches a final answer or conclusion.

## Why It Matters

Most LLM prompting produces a single pass from input to output. ReAct breaks this into an iterative loop, enabling the model to decompose complex tasks, correct errors mid-execution, and incorporate real-world information through tools. This makes agents capable of dynamic problem-solving rather than static text generation.

## Core Concepts

- **Thought**: The model's internal reasoning step. It explains what the model is considering, planning, or inferring before acting.
- **Action**: A concrete operation performed in the environment, typically a tool call (e.g., web search, code execution, database lookup).
- **Observation**: The result returned by the action, fed back into the model's context as new information.
- **Final Answer**: The output produced after sufficient reasoning and acting cycles conclude.
- **Trajectory**: The full sequence of thoughts, actions, and observations across one task execution.

## How It Works (Step-by-Step)

1. The user submits a task or question to the agent.
2. The LLM generates a **Thought** explaining its current understanding and plan.
3. The LLM specifies an **Action** — typically a structured tool call with parameters.
4. The tool executes and returns an **Observation** (result, error, or data).
5. The observation is appended to the context window.
6. The LLM generates another **Thought** based on the updated context.
7. Steps 3–6 repeat until the agent determines it has sufficient information.
8. The LLM outputs a **Final Answer** grounded in the collected observations.

## Architecture / Flow

- User input enters the agent loop
- Agent prompt includes: task description, available tools with schemas, and conversation history
- LLM generates structured output: thought + action + action input
- Tool dispatcher parses the action and routes to the correct tool implementation
- Tool result is formatted as an observation and appended to the prompt
- The loop continues with a new LLM call containing the updated prompt
- Loop terminates when the LLM outputs a designated stop token or "Final Answer" marker
- Output is extracted and returned to the user

## Practical Example

**Task**: "What is the current stock price of NVIDIA and how does it compare to its 52-week high?"

- **Thought**: I need to look up the current NVIDIA stock price and its 52-week high. I will use the financial data tool.
- **Action**: `search_stock(ticker="NVDA", fields=["current_price", "52_week_high"])`
- **Observation**: `{"current_price": 875.40, "52_week_high": 974.00}`
- **Thought**: I have both values. The current price is $875.40. The 52-week high is $974.00. The current price is about 10.1% below the high.
- **Final Answer**: NVIDIA's current stock price is $875.40, which is approximately 10.1% below its 52-week high of $974.00.

## Advantages

- Enables complex multi-step task completion not possible with single-pass generation
- Observations ground reasoning in factual, real-time data rather than model memory
- Intermediate thoughts provide transparency and debuggability
- Errors from one step can be corrected in the next iteration
- Works with any tool that has a callable interface

## Limitations

- Each reasoning step requires a full LLM inference call, increasing latency and cost
- Context window grows with each loop iteration; long trajectories may exceed limits
- Models can enter reasoning loops that fail to converge or terminate
- Prompt formatting must be precise; malformed tool calls break the loop
- Performance degrades on tasks requiring deep domain knowledge the model lacks

## When to Use

- Tasks requiring information retrieval from external systems (search, databases, APIs)
- Multi-step workflows where intermediate results determine next steps
- Problems that benefit from tool-augmented reasoning (calculations, code execution)
- Situations where a single LLM call cannot produce a reliable answer
- Any task where iterative refinement is necessary

## When NOT to Use

- Simple Q&A where a single LLM call is sufficient
- Tasks with no available tools or external data sources
- Latency-critical applications where multiple LLM calls are unacceptable
- Scenarios where the trajectory length is unbounded and costs are uncontrolled
- Pure generation tasks (writing, summarization) that do not require external grounding

## Key Takeaways

- ReAct loops between Thought, Action, and Observation until a final answer is reached
- Each observation is appended to the context, grounding subsequent reasoning
- Tool use is the mechanism that connects LLM reasoning to real-world data
- Transparency of intermediate thoughts aids debugging and trust evaluation
- Computational cost scales with the number of reasoning steps required
