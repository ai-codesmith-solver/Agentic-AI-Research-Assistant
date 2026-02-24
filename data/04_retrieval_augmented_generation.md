# DOCUMENT 4: Retrieval-Augmented Generation (RAG)

## Overview

Retrieval-Augmented Generation (RAG) is a technique that enhances LLM outputs by retrieving relevant external documents at inference time and including them in the model's context before generating a response. Rather than relying solely on knowledge encoded in model weights during training, RAG dynamically fetches pertinent information from a knowledge base, grounding the model's response in retrieved evidence. The core pipeline involves a retriever that selects relevant chunks from a vector store and a generator (the LLM) that synthesizes a response using those chunks.

## Why It Matters

LLMs have a fixed knowledge cutoff and cannot access proprietary, domain-specific, or frequently updated information. RAG addresses this by connecting models to external knowledge stores at query time. It reduces hallucination on factual questions, enables knowledge base updates without retraining the model, and provides verifiable source attribution for generated answers.

## Core Concepts

- **Embedding**: A dense numerical vector representation of text that encodes semantic meaning. Similar texts produce similar vectors in embedding space.
- **Vector Store**: A database optimized for storing and querying embedding vectors. It indexes document chunks and retrieves them by semantic similarity to a query embedding.
- **Chunk**: A fixed unit of text extracted from a source document during preprocessing. Chunks are what get embedded and stored in the vector store.
- **Retriever**: The component that takes a query, converts it to an embedding, and returns the top-k most semantically similar chunks from the vector store.
- **Context Window Injection**: The process of prepending retrieved chunks to the LLM prompt so the model can reference them when generating its answer.
- **Reranker**: An optional secondary model that rescores retrieved chunks by relevance before passing them to the LLM, improving precision over pure vector similarity.

## How It Works (Step-by-Step)

**Indexing phase (offline)**:
1. Source documents are loaded and split into chunks using a chunking strategy.
2. Each chunk is passed through an embedding model, producing a vector.
3. Vectors and their corresponding text chunks are stored in a vector database.

**Retrieval and generation phase (online)**:
1. A user query arrives at the RAG pipeline.
2. The query is converted to an embedding using the same embedding model used during indexing.
3. The vector store performs a similarity search, returning the top-k chunks closest to the query embedding.
4. Optional reranking: retrieved chunks are rescored and filtered.
5. Retrieved chunks are formatted and injected into the LLM prompt as context.
6. The LLM generates a response using both the query and the retrieved context.
7. Optionally, source citations are extracted and returned alongside the answer.

## Embeddings and Vector Search

Embedding models (e.g., OpenAI text-embedding-3, Cohere Embed, BGE) map text to high-dimensional vectors (typically 768–3072 dimensions). Semantic similarity between two texts is measured by cosine similarity or dot product between their vectors. Vector databases (e.g., Pinecone, Weaviate, Chroma, pgvector) implement Approximate Nearest Neighbor (ANN) search algorithms (e.g., HNSW, IVF) that efficiently retrieve the closest vectors from millions of stored embeddings. The quality of retrieval depends heavily on the embedding model's ability to represent domain-specific vocabulary and concepts accurately.

## Chunking Strategy

Chunking determines how documents are split before embedding. This is one of the highest-impact decisions in RAG system design.

- **Fixed-size chunking**: Split by character or token count (e.g., 512 tokens). Simple but may cut sentences mid-thought.
- **Sentence or paragraph chunking**: Split at natural language boundaries. Preserves coherence but produces variable-length chunks.
- **Recursive character splitting**: Attempts multiple separators (paragraph, sentence, word) in order until chunks reach target size. The most common default approach.
- **Semantic chunking**: Uses embedding similarity to detect topic boundaries and split there. Produces semantically coherent chunks but is computationally expensive.
- **Chunk overlap**: Including a small overlap (e.g., 10–20% of chunk size) between adjacent chunks prevents context loss at split boundaries.

Chunk size is a tradeoff: smaller chunks increase retrieval precision but reduce the surrounding context; larger chunks provide more context but reduce retrieval specificity.

## Grounding and Hallucination Prevention

RAG reduces hallucination by providing the model with retrieved evidence that anchors its response. The system prompt should instruct the model to answer only based on the provided context and to state when the context does not contain sufficient information. Source attribution — citing which retrieved chunk supports each claim — enables users to verify answers and detect cases where the model has gone beyond the retrieved content. Hallucination is not eliminated by RAG; it is reduced. Models can still misinterpret retrieved chunks or generate unsupported inferences.

## Practical Example

**Domain**: Internal HR policy chatbot for a company.

- **Indexing**: 200 HR policy PDFs are chunked (512 tokens, 50-token overlap), embedded using OpenAI text-embedding-3-small, and stored in a Chroma vector store.
- **Query**: Employee asks "How many days of parental leave am I entitled to?"
- **Retrieval**: Query is embedded; top-3 chunks retrieved from the vector store, all from the Parental Leave Policy document.
- **Generation**: LLM is prompted with the retrieved chunks and generates: "According to the Parental Leave Policy, full-time employees are entitled to 16 weeks of paid parental leave." with a citation to the source document.

## Advantages

- Enables LLMs to answer questions about private, domain-specific, or recent information
- Reduces hallucination on factual questions by grounding answers in retrieved evidence
- Knowledge base can be updated without retraining or fine-tuning the LLM
- Source attribution supports auditability and trust in enterprise settings
- Effective for large knowledge bases that cannot fit in the model's context window

## Limitations

- Retrieval quality is the bottleneck: if relevant chunks are not retrieved, the LLM cannot answer correctly even if the information exists in the knowledge base
- Chunking and embedding quality require careful tuning for domain-specific content
- Multi-hop questions (requiring synthesis across many documents) are difficult for standard RAG
- Adds latency from the retrieval step before generation can begin
- Embedding and vector store infrastructure adds operational complexity

## When to Use

- Answering questions over large private document collections (contracts, policies, manuals)
- Applications requiring up-to-date information not present in training data
- Systems where source attribution and factual grounding are required
- Domain-specific assistants where the LLM has insufficient specialized knowledge
- Knowledge bases too large to include in a single context window

## When NOT to Use

- Tasks where the LLM already has reliable knowledge (general coding, math, well-known facts)
- Real-time data needs (stock prices, live sensor data) — use tool calling instead
- Very small knowledge bases that fit directly in the context window — use direct injection
- Questions requiring complex multi-document reasoning — consider fine-tuning or agentic approaches
- Simple generation tasks with no factual grounding requirement

## Key Takeaways

- RAG retrieves relevant document chunks at inference time and injects them into the LLM prompt
- Embeddings convert text to semantic vectors; vector stores retrieve them by similarity
- Chunking strategy significantly impacts retrieval quality and must be tuned per use case
- RAG reduces but does not eliminate hallucination; model behavior within context still matters
- Rerankers and query rewriting are common enhancements to improve retrieval precision
- RAG is best suited for knowledge-intensive tasks over private or frequently updated document sets
