import os
from langchain_community.document_loaders import (
    DirectoryLoader,
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
    CSVLoader,
)
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from src.config import (
    DATA_PATH,
    VECTOR_STORE_PATH,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    EMBEDDING_MODEL_NAME,
)

# --- Document Loaders Mapping ---
DOCUMENT_MAP = {
    ".pdf": PyPDFLoader,
    ".docx": Docx2txtLoader,
    ".txt": TextLoader,
    ".csv": CSVLoader,
}

def load_documents(path):
    """Loads documents from the specified directory using various loaders."""
    loader = DirectoryLoader(
        path,
        loader_cls=TextLoader,  # Default loader
        use_multithreading=True,
        show_progress=True,
        silent_errors=True,
    )
    return loader.load()

def split_text(documents):
    """Splits documents into smaller chunks for processing."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    return text_splitter.split_documents(documents)

def main():
    """Main function to ingest data into the vector store."""
    print("--- Starting Data Ingestion ---")

    # 1. Load Documents
    print(f"Loading documents from: {DATA_PATH}")
    documents = load_documents(DATA_PATH)
    if not documents:
        print("No documents found. Exiting.")
        return
    print(f"Loaded {len(documents)} documents.")

    # 2. Split Text
    print("Splitting documents into chunks...")
    texts = split_text(documents)
    print(f"Created {len(texts)} text chunks.")

    # 3. Create Embeddings
    print(f"Creating embeddings with model: {EMBEDDING_MODEL_NAME}")
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)

    # 4. Build and Save Vector Store
    print("Building FAISS vector store...")
    vector_store = FAISS.from_documents(texts, embeddings)
    vector_store.save_local(VECTOR_STORE_PATH)

    print("--- Data Ingestion Complete ---")
    print(f"Vector store saved at: {VECTOR_STORE_PATH}")

if __name__ == "__main__":
    main()
