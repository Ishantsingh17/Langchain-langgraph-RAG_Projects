
import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader, PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import FAISS

# Define the path for the knowledge base and the vector store
KNOWLEDGE_BASE_DIR = "knowledge_base"
VECTOR_STORE_DIR = "vector_store"

def embed_documents():
    """
    Loads documents from the knowledge base, splits them into chunks, creates embeddings,
    and stores them in a FAISS vector store.
    """
    # Initialize the directory loader with custom loaders for different file types
    documents = []
    for ext, loader_cls in {
        ".txt": TextLoader,
        ".md": TextLoader,
        ".pdf": PyPDFLoader,
    }.items():
        loader = DirectoryLoader(
            KNOWLEDGE_BASE_DIR,
            glob=f"**/*{ext}",
            use_multithreading=True,
            show_progress=True,
            loader_cls=loader_cls,
        )
        documents.extend(loader.load())

    

    # Split the documents into smaller chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    docs = text_splitter.split_documents(documents)

    # Create embeddings using SentenceTransformers
    embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

    # Create a FAISS vector store from the documents and embeddings
    db = FAISS.from_documents(docs, embeddings)

    # Save the vector store locally
    db.save_local(VECTOR_STORE_DIR)

    print(f"Successfully embedded {len(documents)} documents.")
    print(f"Vector store saved to {VECTOR_STORE_DIR}")

if __name__ == "__main__":
    embed_documents()
