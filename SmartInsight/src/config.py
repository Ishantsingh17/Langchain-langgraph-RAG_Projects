import os
from dotenv import load_dotenv

load_dotenv()

# --- API and Model Configuration ---
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "AIzaSyAgfqzEX9KMQMIdRPDOWJ6BSLkPynelVIA")
LLM_MODEL_NAME = "gemma-3-27b-it"
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# --- Vector Database Configuration ---
VECTOR_STORE_PATH = "./vector_store"

# --- Data Ingestion Configuration ---
DATA_PATH = "./data"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100

# --- Email Configuration ---
SMTP_SERVER = "smtp.office365.com"
SMTP_PORT = 587
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")
