import streamlit as st
import os
import google.generativeai as genai
from google.generativeai.generative_models import GenerativeModel
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import ast
import json

# Configure the Gemini API key from environment variable
API_KEY = "AIzaSyAffqdHdPrF9Mk9Rs6dZvtcrcY_bJqJ0WY"
if not API_KEY:
    st.error("Please set the GOOGLE_API_KEY environment variable.")
    st.stop()

st.warning("The API key is hardcoded in the app. For security reasons, it is recommended to use environment variables.")
genai.configure(api_key=API_KEY)

st.set_page_config(layout="wide")

st.title("Code Analyzer with RAG")

# --- UI for Code Input ---
st.subheader("📝 Your Code")
uploaded_file = st.file_uploader(
    "Upload a code file", type=["py", "java", "js", "c", "cpp"]
)
code_snippet = st.text_area("Or enter your code snippet here:", height=200)

def get_vector_store(text_chunks):
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vector_store = FAISS.from_texts(text_chunks, embedding=embeddings)
    return vector_store

if 'question_input' not in st.session_state:
    st.session_state.question_input = ""

if st.button("Process Code"):
    st.session_state.explanation = ""
    st.session_state.question = ""
    st.session_state.vector_store = None
    st.session_state.questions = []


    if uploaded_file is not None:
        code_snippet = uploaded_file.read().decode("utf-8")
        st.subheader("Code from uploaded file:")
        st.code(code_snippet)

    if code_snippet:
        with st.spinner("Analyzing the code..."):
            try:
                # 1. Split the code into chunks
                text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=1000,
                    chunk_overlap=200
                )
                text_chunks = text_splitter.split_text(code_snippet)

                # 2. Create and store the vector store
                st.session_state.vector_store = get_vector_store(text_chunks)

                # 3. Generate explanation
                # Using the model specified by the user.
                model = GenerativeModel("gemma-3-27b-it")
                explanation_prompt = f'''
                You are an expert code analyst. Explain the following code snippet in a clear and concise way like explaining to a 5 year old.
                Focus on the overall functionality, key components, and how they work together.

                Code:
                ---
                {code_snippet}
                ---
                '''
                response = model.generate_content(explanation_prompt)
                st.session_state.explanation = response.text

                # 4. Generate questions
                questions_prompt = f'''
                Based on the following code, generate 3 insightful questions that a user might ask to understand it better.
                Present the questions as a Python list of strings.

                Code:
                ---
                {code_snippet}
                ---
                Example output:
                ["What is the purpose of the `get_vector_store` function?", "How is the RAG model implemented?", "What happens when a file is uploaded?"]
                '''
                response = model.generate_content(questions_prompt)
                st.session_state.questions = [q.strip() for q in response.text.replace('[','').replace(']','').replace('"','').split(',')]


                st.success("Code processed successfully! Here's an explanation and some suggested questions.")

            except Exception as e:
                st.error(f"An error occurred: {e}")
    else:
        st.warning("Please upload a file or enter a code snippet.")

if st.session_state.get("explanation"):
    st.subheader("💡 Code Explanation")
    st.write(st.session_state.explanation)

if st.session_state.get("questions"):
    st.subheader("🤔 Suggested Questions")
    for q in st.session_state.questions:
        if st.button(q, key=f"question_button_{q}"):
            st.session_state.question_input = q
            
if st.session_state.get("vector_store") is not None:
    st.subheader("❓ Ask a question about the code")
    question = st.text_input("Your question:", key="question_input")

    if st.button("Ask") or st.session_state.question_input:
        if st.session_state.question_input:
            if st.session_state.vector_store is not None:
                with st.spinner("Searching for answers..."):
                    try:
                        # 1. Search the vector store
                        docs = st.session_state.vector_store.similarity_search(
                            st.session_state.question_input, k=3
                        )
                        context = "\n".join([doc.page_content for doc in docs])

                        # 2. Generate answer with RAG
                        model = GenerativeModel("gemma-3-27b-it")
                        rag_prompt = f'''
                        You are an AI assistant. Based on a code context, answer the user's question.
                        If the question is not related to the context, say that you cannot answer.

                        Context:
                        ---
                        {context}
                        ---

                        Question: {st.session_state.question_input}
                        '''
                        response = model.generate_content(rag_prompt)
                        answer = response.text
                        st.subheader("💡 Answer:")
                        st.write(answer)
                        
                    except Exception as e:
                        st.error(f"An error occurred: {e}")
            else:
                st.error("Vector store is not initialized. Please process your code first.")
        else:
            st.warning("Please enter a question.")