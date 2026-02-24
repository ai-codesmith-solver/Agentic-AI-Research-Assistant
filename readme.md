# 🧠 Agentic AI Research Assistant

> A production-grade, modular **Agentic AI Research Assistant** built with LangChain, LangGraph, FastAPI, and Google Gemini — capable of answering questions, searching the web, retrieving documents, maintaining memory, communicating with an MCP tool server, and streaming responses in real time.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Agent** | LangChain-powered agent with tool-use and reasoning capabilities |
| 🔍 **Web Search** | Real-time web search via Tavily Search API |
| 📖 **Wikipedia Search** | Instant encyclopedia lookups through LangChain's Wikipedia wrapper |
| 📰 **News Fetching** | Latest news articles from Google News RSS feed |
| 📈 **Stock Info** | Live stock prices via Alpha Vantage API |
| 🔬 **Research Papers** | Academic paper search powered by OpenAlex API |
| 📚 **RAG Pipeline** | Retrieval-Augmented Generation from your own documents |
| 🧩 **MCP Tool Server** | FastMCP server exposing tools as callable services |
| 🧠 **Conversation Memory** | Persistent memory with LangGraph's `MemorySaver` |
| 🌊 **Streaming Responses** | Real-time streamed output from the LLM |
| 🔬 **LangSmith Tracing** | Full observability and debugging via LangSmith |
| ⚡ **FastAPI Backend** | Clean, validated REST API with Pydantic schemas |

---

## 🏗️ Architecture

```
Agentic AI Research Assistant/
│
├── app.py                        # FastAPI application entrypoint
├── requirments.txt               # Python dependencies
├── pyproject.toml                # Project metadata
├── .env                          # API keys & environment config
├── .gitignore
│
├── data/                         # Documents for RAG ingestion
│
├── src/
│   ├── config/
│   │   └── config.py             # Centralized Pydantic settings (singleton)
│   │
│   ├── llm/
│   │   └── llm.py                # Google Gemini LLM client factory
│   │
│   ├── agnet/
│   │   └── agnet.py              # LangChain agent initialization
│   │
│   ├── memory/
│   │   └── memory.py             # LangGraph MemorySaver for conversation state
│   │
│   ├── tools/
│   │   └── tools.py              # LangChain tool definitions
│   │
│   ├── mcp_server.py/
│   │   └── mcp_server.py         # FastMCP server with 5 exposed tools
│   │
│   ├── rag/
│   │   ├── rag.py                # RAG pipeline orchestrator
│   │   ├── ingestion_pipeline/
│   │   │   ├── load_docs.py      # Document loading & chunking
│   │   │   ├── embeddings.py     # HuggingFace embedding client
│   │   │   └── vectore_store.py  # Pinecone vector store creation
│   │   └── retrival_pipeline/
│   │       └── retriver.py       # Retriever from vector store
│   │
│   ├── main_pipeline/
│   │   └── main.py               # Core execution pipeline coordinator
│   │
│   ├── routes/
│   │   └── routes.py             # FastAPI router & endpoint definitions
│   │
│   └── schema/
│       └── schema.py             # Pydantic request/response models
│
└── test/                         # Test suite
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **LLM** | Google Gemini (`gemini-2.5-flash`) via `langchain-google-genai` |
| **Agent Framework** | LangChain + LangGraph |
| **Memory** | LangGraph `MemorySaver` |
| **Embeddings** | HuggingFace `sentence-transformers/all-MiniLM-L6-v2` |
| **Vector Store** | Pinecone (dimension: 384) |
| **MCP Server** | FastMCP |
| **Web Search** | Tavily Search API |
| **Wikipedia** | LangChain `WikipediaQueryRun` |
| **News** | Google News RSS + `feedparser` |
| **Stock Data** | Alpha Vantage API |
| **Research Papers** | OpenAlex API |
| **API Backend** | FastAPI |
| **Config Management** | Pydantic Settings (`pydantic-settings`) |
| **Observability** | LangSmith (tracing & debugging) |

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd "Agentic AI Research Assistant"
```

### 2. Set Up a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirments.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root (or edit the existing one):

```env
# LLM
GEMINI_API_KEY="your_gemini_api_key"

# Web Search
TAVILY_API_KEY="your_tavily_api_key"

# Vector Store
PINECONE_API_KEY="your_pinecone_api_key"

# Embeddings
HUGGINGFACE_API_TOKEN="your_huggingface_token"

# Stock Data
ALPHA_VANTAGE_KEY="your_alpha_vantage_key"

# LangSmith Observability
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT="https://api.smith.langchain.com"
LANGCHAIN_API_KEY="your_langsmith_api_key"
LANGCHAIN_PROJECT="genai_rag_&_agent"
```

> ⚠️ **Never commit your `.env` file to version control.** It is already listed in `.gitignore`.

### 5. Add Your Documents (for RAG)

Place any PDF, TXT, or supported document files into the `data/` folder. The RAG pipeline will automatically load, chunk, embed, and index them into Pinecone.

### 6. Run the Application

```bash
uvicorn app:app --reload
```

The API will be available at `http://localhost:8000`.

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check & welcome message |
| `POST` | `/chatbot` | Send a query and get an AI-generated response |

### Request Schema (`POST /chatbot`)

```json
{
  "query": "What are the latest advancements in quantum computing?"
}
```

### Response Schema

```json
{
  "response": "Based on recent research...",
  "tools_used": ["web_search_tool", "search_openalex"],
  "retrieved_docs": ["doc_chunk_1", "doc_chunk_2"]
}
```

---

## 🔌 MCP Tool Server

The `mcp_server.py` exposes the following tools via **FastMCP**, making them callable by the agent or any compatible MCP client:

| Tool | Description |
|---|---|
| `web_search_tool` | Real-time web search via Tavily |
| `wikipedia_search_tool` | Wikipedia summaries & content |
| `stock_info_tool` | Live stock price by ticker symbol (e.g., `AAPL`, `TSLA`) |
| `search_news` | Latest news from Google News RSS |
| `search_openalex` | Academic paper search using the OpenAlex API |

---

## 🧠 RAG Pipeline

The RAG system powers the assistant's ability to answer questions from **your own documents**:

```
data/ (your documents)
    ↓ load_docs.py     → Load & split into chunks
    ↓ embeddings.py    → Embed via HuggingFace all-MiniLM-L6-v2
    ↓ vectore_store.py → Index into Pinecone
    ↓ retriver.py      → Retrieve top-K relevant chunks
    ↓ Agent            → Augment LLM prompt with context
```

**Configuration** (in `config.py`):

| Setting | Default | Description |
|---|---|---|
| `embedding_model_name` | `sentence-transformers/all-MiniLM-L6-v2` | Embedding model |
| `vector_dimension` | `384` | Embedding dimensions |
| `pinecone_index_name` | `genai-rag-agent` | Pinecone index name |
| `top_k` | `2` | Number of docs retrieved |
| `data_path` | `data` | Document source folder |

---

## 🔬 Observability with LangSmith

This project integrates **LangSmith** for full tracing, debugging, and evaluation of every agent run.

Enable it in your `.env`:

```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY="your_langsmith_api_key"
LANGCHAIN_PROJECT="genai_rag_&_agent"
```

Once configured, every LLM call, tool invocation, and retrieval step is automatically logged and visible in your [LangSmith dashboard](https://smith.langchain.com).

---

## ⚙️ Configuration Reference

All configuration is managed in `src/config/config.py` using Pydantic Settings:

```python
# LLM
GEMINI_API_KEY        → Google Gemini API key
MODEL_NAME            → LLM model name (default: gemini-2.5-flash)
TEMPERATURE           → LLM temperature (default: 0.4)

# Embeddings & RAG
EMBEDDING_MODEL_NAME  → HuggingFace model for embeddings
TOP_K                 → Number of retrieved document chunks
DATA_PATH             → Folder containing source documents

# Vector Store
PINECONE_API_KEY      → Pinecone API key
PINECONE_INDEX_NAME   → Name of the Pinecone index
VECTOR_DIMENSION      → Embedding vector size (384)
```

The `get_settings()` function uses `@lru_cache` — it returns the **same singleton instance** on every call for efficiency.

---

## 📁 Module Responsibilities

| Module | Responsibility |
|---|---|
| `config/` | Singleton settings via Pydantic, loads `.env` |
| `llm/` | Initializes and returns a Gemini LLM client |
| `agnet/` | Creates and configures the LangChain AI agent |
| `memory/` | Manages cross-turn memory with LangGraph `MemorySaver` |
| `tools/` | Defines agent-accessible tools via LangChain `@tool` |
| `mcp_server.py/` | Runs a FastMCP server exposing tools as services |
| `rag/` | Full RAG pipeline: ingestion → embedding → retrieval |
| `main_pipeline/` | Orchestrates agent + RAG + memory together |
| `routes/` | FastAPI routes: `/` health check, `/chatbot` query endpoint |
| `schema/` | Pydantic models for request/response validation |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "feat: add my feature"`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

---

## 📄 License

This project is for educational purposes and mirrors real-world agentic AI system design patterns.

---

> Built with ❤️ by Ayush — learning by building production-grade AI systems.
