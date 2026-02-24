"""
load_docs.py

Handles the ingestion and processing of documents from a directory,
supporting PDF and Markdown formats, and splitting them into smaller chunks
for vector indexing.
"""
from langchain_community.document_loaders import PyMuPDFLoader, UnstructuredMarkdownLoader,DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

def load_docs_from_directory(directory_path):
    """
    Load documents from a specified directory, supporting PDF and Markdown formats.
    Args:
        directory_path (str): The path to the directory containing the documents.
    Returns:
        list: A list of loaded documents.
    """

    # Load PDF documents
    pdf_loader = DirectoryLoader(directory_path, glob="*.pdf",loader_cls=PyMuPDFLoader)
    pdf_docs = pdf_loader.load()

    # Load Markdown documents
    md_loader = DirectoryLoader(directory_path, glob="*.md",loader_cls=UnstructuredMarkdownLoader)
    md_docs =  md_loader.load()

    # combine all docs
    all_docs = pdf_docs + md_docs

    return all_docs


def split_docs(all_docs, chunk_size=1000, chunk_overlap=200):
    text_splitter= RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks= text_splitter.split_documents(all_docs)
    return chunks