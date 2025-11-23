import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import PyPDF2
import ollama
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import os

# Download NLTK data (if not already downloaded)
try:
    nltk.data.find('corpora/stopwords')
except Exception as e:
    nltk.download('stopwords')
try:
    nltk.data.find('tokenizers/punkt')
except Exception as e:
    nltk.download('punk"DownloadError" is not a known attribute of module "nltkt')

class RAGChatbot:
    def __init__(self, master):
        self.master = master
        master.title("RAG Chatbot")
        master.geometry("800x600")

        self.documents = []
        self.document_vectors = {}
        self.vectorizer = TfidfVectorizer()
        self.tfidf_matrix = None

        # UI Elements
        self.create_widgets()

    def create_widgets(self):
        # Document Upload Frame
        upload_frame = tk.Frame(self.master, bd=2, relief="groove", padx=10, pady=10)
        upload_frame.pack(pady=10, fill="x")

        tk.Label(upload_frame, text="Document Upload").pack()
        self.upload_button = tk.Button(upload_frame, text="Upload Document (PDF/TXT)", command=self.upload_document)
        self.upload_button.pack(pady=5)
        self.document_list_label = tk.Label(upload_frame, text="Uploaded Documents: None")
        self.document_list_label.pack()

        # Chat Frame
        chat_frame = tk.Frame(self.master, bd=2, relief="groove", padx=10, pady=10)
        chat_frame.pack(pady=10, fill="both", expand=True)

        tk.Label(chat_frame, text="Chat").pack()
        self.chat_history = scrolledtext.ScrolledText(chat_frame, wrap=tk.WORD, state="disabled", width=70, height=20)
        self.chat_history.pack(pady=5, fill="both", expand=True)

        self.query_label = tk.Label(chat_frame, text="Your Query:")
        self.query_label.pack(pady=5)
        self.query_entry = tk.Entry(chat_frame, width=60)
        self.query_entry.pack(pady=5)
        self.query_entry.bind("<Return>", self.process_query_event)

        self.send_button = tk.Button(chat_frame, text="Send", command=self.process_query)
        self.send_button.pack(pady=5)

    def upload_document(self):
        file_paths = filedialog.askopenfilenames(
            filetypes=[("PDF files", "*.pdf"), ("Text files", "*.txt")]
        )
        if not file_paths:
            return

        for file_path in file_paths:
            try:
                text_content = ""
                if file_path.endswith(".pdf"):
                    text_content = self._extract_text_from_pdf(file_path)
                elif file_path.endswith(".txt"):
                    with open(file_path, "r", encoding="utf-8") as f:
                        text_content = f.read()

                if text_content:
                    self.documents.append({"path": file_path, "content": text_content})
                    self._update_document_list_label()
                    self._process_documents_for_vectorization()
                    messagebox.showinfo("Success", f"Document '{os.path.basename(file_path)}' uploaded and processed.")
                else:
                    messagebox.showwarning("Warning", f"Could not extract text from '{os.path.basename(file_path)}'.")
            except Exception as e:
                messagebox.showerror("Error", f"Error processing '{os.path.basename(file_path)}': {e}")

    def _extract_text_from_pdf(self, pdf_path):
        text = ""
        with open(pdf_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            for page_num in range(len(reader.pages)):
                text += reader.pages[page_num].extract_text()
        return text

    def _update_document_list_label(self):
        if self.documents:
            doc_names = [os.path.basename(doc["path"]) for doc in self.documents]
            self.document_list_label.config(text="Uploaded Documents: " + ", ".join(doc_names))
        else:
            self.document_list_label.config(text="Uploaded Documents: None")

    def _process_documents_for_vectorization(self):
        if not self.documents:
            return

        corpus = [doc["content"] for doc in self.documents]
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
        # Store document vectors (TF-IDF values)
        for i, doc in enumerate(self.documents):
            self.document_vectors[doc["path"]] = self.tfidf_matrix[i]

    def process_query_event(self, event):
        self.process_query()

    def process_query(self):
        query = self.query_entry.get().strip()
        if not query:
            messagebox.showwarning("Warning", "Please enter a query.")
            return

        self._add_to_chat_history(f"You: {query}", "user")
        self.query_entry.delete(0, tk.END)

        if not self.documents:
            self._add_to_chat_history("Bot: Please upload documents first.", "bot")
            return

        try:
            # 1. Retrieve relevant documents
            relevant_docs_content = self._retrieve_relevant_documents(query)

            # 2. Generate response using LLM
            if relevant_docs_content:
                context = " ".join(relevant_docs_content)
                prompt = f"""Based on the following context, answer the query:

Context: {context}

Query: {query}"""
                response = self._generate_llm_response(prompt)
            else:
                response = self._generate_llm_response(query) # Fallback if no relevant docs found

            self._add_to_chat_history(f"Bot: {response}", "bot")

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during query processing: {e}")
            self._add_to_chat_history("Bot: Sorry, an error occurred.", "bot")

    def _retrieve_relevant_documents(self, query, top_n=3):
        if self.tfidf_matrix is None:
            return []

        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        # Get indices of top_n most similar documents
        top_doc_indices = similarities.argsort()[-top_n:][::-1]
        
        relevant_contents = []
        for idx in top_doc_indices:
            # Only include documents with a similarity score above a threshold
            if similarities[idx] > 0.1:  # Adjustable threshold
                relevant_contents.append(self.documents[idx]["content"])
        return relevant_contents

    def _generate_llm_response(self, prompt):
        # This is where you'd interact with the OLLAMA model
        # For demonstration, let's use a placeholder
        try:
            # Ensure the Ollama server is running and the model is pulled
            # Example: ollama run llama2
            response = ollama.chat(model='llama3.2:3b', messages=[{'role': 'user', 'content': prompt}])
            return response['message']['content']
        except Exception as e:
            messagebox.showerror("Ollama Error", f"Could not connect to Ollama or generate response. Make sure Ollama server is running and 'llama2' model is pulled. Error: {e}")
            return "I'm sorry, I couldn't connect to the LLM. Please ensure Ollama is running and the 'llama2' model is available."

    def _add_to_chat_history(self, message, sender):
        self.chat_history.config(state="normal")
        if sender == "user":
            self.chat_history.insert(tk.END, f"{message}\n", "user_tag")
        else:
            self.chat_history.insert(tk.END, f"{message}\n", "bot_tag")
        self.chat_history.config(state="disabled")
        self.chat_history.yview(tk.END)

def main():
    root = tk.Tk()
    app = RAGChatbot(root)
    root.mainloop()

if __name__ == "__main__":
    main()
