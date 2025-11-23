import streamlit as st
from src.rag_core import get_rag_chain
from src.email_agent import create_email_draft, send_email

# --- Streamlit Page Configuration ---
st.set_page_config(page_title="SmartInsight", layout="wide")

# --- Main Application ---
st.title("SmartInsight: Your GenAI Assistant")

# --- Sidebar for Configuration ---
st.sidebar.header("Configuration")
role = st.sidebar.selectbox("Select Your Role", ["Manager", "Developer", "QA"])

# --- Main Content ---
st.header(f"Query as a {role}")
query = st.text_input("Enter your question:", "")

if st.button("Get Answer"):
    if query:
        with st.spinner("Retrieving and generating answer..."):
            rag_chain = get_rag_chain(role)
            answer = rag_chain.invoke(query)
            st.session_state.answer = answer  # Save answer to session state

if "answer" in st.session_state:
    st.markdown(st.session_state.answer)

    st.sidebar.header("Email This Summary")
    to_email = st.sidebar.text_input("Recipient Email:", "singh.ishant@tcs.com")
    subject = st.sidebar.text_input("Subject:", f"Update: {query[:50]}...")

    if st.sidebar.button("Send Email"):
        if to_email:
            with st.spinner("Sending email..."):
                draft = create_email_draft(
                    to_email,
                    subject,
                    st.session_state.answer
                )
                success, message = send_email(draft)
                if success:
                    st.sidebar.success(message)
                else:
                    st.sidebar.error(message)
        else:
            st.sidebar.warning("Please enter a recipient email.")
