
import os
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import FAISS

# Define the path for the vector store
VECTOR_STORE_DIR = "vector_store"

# Load the embeddings model
embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

# Load the FAISS vector store
if os.path.exists(VECTOR_STORE_DIR):
    db = FAISS.load_local(VECTOR_STORE_DIR, embeddings, allow_dangerous_deserialization=True)
else:
    db = None

def get_retriever(k=5):
    """
    Returns a retriever for the FAISS vector store.
    """
    if db:
        return db.as_retriever(search_kwargs={"k": k})
    return None
