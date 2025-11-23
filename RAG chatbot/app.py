import os
import json
import hashlib
import math
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
import ollama
import PyPDF2

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'uploaded_files'
VECTOR_FILE = 'vectors.json'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'md'} # Add more as needed
OLLAMA_MODEL = 'llama3.2:3b' # Ensure this model is pulled in Ollama

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB limit

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize ollama client
ollama_client = ollama.Client(host='http://localhost:11434')

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_vectors():
    if os.path.exists(VECTOR_FILE) and os.path.getsize(VECTOR_FILE) > 0:
        with open(VECTOR_FILE, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {"files": {}, "chunks": []}
    return {"files": {}, "chunks": []}

def save_vectors(data):
    with open(VECTOR_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def get_file_hash(filepath):
    hasher = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(8192):
            hasher.update(chunk)
    return hasher.hexdigest()

def cosine_similarity(vec1, vec2):
    dot_product = sum(v1 * v2 for v1, v2 in zip(vec1, vec2))
    magnitude1 = math.sqrt(sum(v1**2 for v1 in vec1))
    magnitude2 = math.sqrt(sum(v2**2 for v2 in vec2))
    if not magnitude1 or not magnitude2:
        return 0.0
    return dot_product / (magnitude1 * magnitude2)

def chunk_text(text, chunk_size=500, overlap=50):
    chunks = []     
    words = text.split()
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks

def process_file_for_rag(filepath, original_filename):
    file_hash = get_file_hash(filepath)
    vectors_data = load_vectors()

    if file_hash in vectors_data["files"]:
        print(f"File {original_filename} (hash: {file_hash}) already processed. Skipping.")
        return file_hash

    content = ""
    if original_filename.lower().endswith('.pdf'):
        try:
            pdf_reader = PyPDF2.PdfReader(filepath)
            for page_num in range(len(pdf_reader.pages)):
                content += pdf_reader.pages[page_num].extract_text() + '\n'
        except Exception as e:
            print(f"Error reading PDF file {filepath}: {e}")
            return None
    else: # For .txt, .md, etc.
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f"Error reading file {filepath}: {e}")
            return None

    chunks = chunk_text(content)
    file_chunks_data = []

    for i, chunk in enumerate(chunks):
        try:
            embedding_response = ollama_client.embeddings(model=OLLAMA_MODEL, prompt=chunk)
            embedding = embedding_response['embedding']
            chunk_id = f"{file_hash}_{i}"
            file_chunks_data.append({
                "chunk_id": chunk_id,
                "file_hash": file_hash,
                "filename": original_filename,
                "text": chunk,
                "embedding": embedding
            })
        except ollama.ResponseError as e:
            print(f"Ollama Response Error for chunk {i} of {original_filename}: {e}")
            print("Please ensure Ollama server is running and the model is available.")
            return None # Stop processing this file if Ollama fails
        except Exception as e:
            print(f"Unexpected error generating embedding for chunk {i} of {original_filename}: {e}")
            return None # Stop processing this file if an unexpected error occurs

    vectors_data["files"][file_hash] = {
        "filename": original_filename,
        "path": filepath,
        "last_accessed": os.path.getmtime(filepath),
        "size": os.path.getsize(filepath),
        "processed_chunks": len(file_chunks_data)
    }
    vectors_data["chunks"].extend(file_chunks_data)
    save_vectors(vectors_data)
    return file_hash


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

        # Check for file existence and hash for deduplication
        file_exists = False
        existing_file_hash = None
        if os.path.exists(filepath):
            # For simplicity, if filename exists, assume it's the same file.
            # A more robust check would involve comparing hashes before saving.
            # For now, we'll save and then check hash.
            pass

        # Save to a temporary path first to calculate hash
        temp_filepath = os.path.join(app.config['UPLOAD_FOLDER'], "temp_" + filename)
        file.save(temp_filepath)

        file_hash = get_file_hash(temp_filepath)
        vectors_data = load_vectors()

        if file_hash in vectors_data["files"]:
            os.remove(temp_filepath) # Remove the temporary duplicate file
            return jsonify({"message": f"File '{filename}' already exists and processed."}), 200

        # If not a duplicate, save with hash as filename
        unique_filename = file_hash + os.path.splitext(filename)[1] # Use hash as filename, keep original extension
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        os.rename(temp_filepath, filepath) # Move temp file to its permanent unique name

        processed_hash = process_file_for_rag(filepath, filename) # Pass original filename for metadata
        if processed_hash:
            return jsonify({"message": f"File '{filename}' uploaded and processed successfully."}), 200
        else:
            # If processing failed, remove the uniquely named file
            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except OSError as e:
                    print(f"Error cleaning up failed processed file {filepath}: {e}")
            return jsonify({"error": f"Failed to process file '{filename}'."}), 500
    else:
        return jsonify({"error": "File type not allowed."}), 400

@app.route('/ask', methods=['POST'])
def ask_question():
    data = request.get_json()
    query = data.get('question')
    if not query:
        return jsonify({"error": "No question provided."}), 400

    try:
        query_embedding_response = ollama_client.embeddings(model=OLLAMA_MODEL, prompt=query)
        query_embedding = query_embedding_response['embedding']
    except Exception as e:
        return jsonify({"error": f"Failed to generate query embedding: {e}"}), 500

    print(f"Query: {query}")
    print(f"Query Embedding (first 5 elements): {query_embedding[:5]}...")

    vectors_data = load_vectors()
    if not vectors_data["chunks"]:
        return jsonify({"response": "No documents processed yet. Please upload a file first."}), 200

    # Find relevant chunks
    scored_chunks = []
    for chunk_data in vectors_data["chunks"]:
        similarity = cosine_similarity(query_embedding, chunk_data["embedding"])
        scored_chunks.append((similarity, chunk_data))
        print(f"  Chunk: '{chunk_data['text'][:50]}...' | Similarity: {similarity:.4f}")

    # Sort by similarity in descending order
    scored_chunks.sort(key=lambda x: x[0], reverse=True)

    print("\nTop Scored Chunks (before thresholding):")
    for score, chunk in scored_chunks[:5]: # Print top 5 for inspection
        print(f"  Score: {score:.4f} | Text: '{chunk['text'][:50]}...' ")

    # Take top N chunks as context
    top_n_chunks = 3 # Can be adjusted
    context_chunks = [chunk[1]["text"] for chunk in scored_chunks[:top_n_chunks] if chunk[0] > 0.5] # Only include if similarity is above a threshold

    if not context_chunks:
        return jsonify({"response": "I couldn't find relevant information in the uploaded documents for your question. Please try rephrasing or upload more relevant files."}), 200

    context = "\\n\\n".join(context_chunks)

    # Generate response using Ollama
    try:
        full_prompt = f"Based on the following context, answer the question. If the answer is not in the context, state that you don't have enough information.\n\nContext:\n{context}\n\nQuestion: {query}\nAnswer:"
        response = ollama_client.chat(model=OLLAMA_MODEL, messages=[
            {'role': 'system', 'content': 'You are a helpful assistant that answers questions based on provided context.'},
            {'role': 'user', 'content': full_prompt}
        ])
        generated_response = response['message']['content']
        return jsonify({"response": generated_response}), 200
    except ollama.ResponseError as e:
        return jsonify({"error": f"Failed to generate response from LLM. Please ensure Ollama server is running and the model '{OLLAMA_MODEL}' is available: {e}"}), 500
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred while generating LLM response: {e}"}), 500

if __name__ == '__main__':
    app.run(debug=True)
