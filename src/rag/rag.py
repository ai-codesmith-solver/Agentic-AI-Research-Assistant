"""
rag.py

Orchestrates the main Retrieval-Augmented Generation (RAG) pipeline.
It handles loading documents, creating vector embeddings, and initializing the retriever.
"""
from src.rag.ingestion_pipeline.load_docs import load_docs_from_directory, split_docs
from src.rag.ingestion_pipeline.embeddings import get_embeddings
from src.rag.ingestion_pipeline.vectore_store import get_existing_vector_store
from src.rag.retrival_pipeline.retriver import create_retriever
from src.config.config import settings


def main_rag_pipeline(directory_path=settings.data_path, model_name=settings.embedding_model_name):
    # Step 1: Load and split documents
    documents = load_docs_from_directory(directory_path)
    chunks = split_docs(documents)

    # Step 2: Get embeddings client
    embeddings_client = get_embeddings(model_name)

    # Step 3: Create vector store
    vector_store = get_existing_vector_store(settings.pinecone_index_name, embeddings_client)

    # Step 4: Create retriever
    retriever = create_retriever(vector_store,settings.top_k)

    return retriever

"For testing the RAG pipeline independently" 

# if __name__ == "__main__":
#     retriever = main_rag_pipeline()
#     # Example usage: retrieve relevant documents for a query
#     query = "What ReAct agent?"
#     relevant_docs = retriever.invoke(query)
#     print(relevant_docs)