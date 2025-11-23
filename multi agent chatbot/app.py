import streamlit as st
import os
from dotenv import load_dotenv
from multi_agent_system import run_multi_agent_system # Import the function

# Load environment variables
load_dotenv()

st.set_page_config(layout="wide")

st.title("Multi-Agent AI Chatbot for Prototype Documentation")
st.subheader("Generate comprehensive documentation for your enterprise AI applications.")

# Initialize session state for pdf_path if it doesn't exist
if 'pdf_path' not in st.session_state:
    st.session_state.pdf_path = None

with st.form("ai_app_form"):
    st.write("Please provide details about your AI application:")

    demo_name = st.text_input("1. Demo/Concept of the AI App", placeholder="e.g., Automated Payroll System")
    functions_addressed = st.text_area("2. Business Functions Addressed", placeholder="e.g., Finance, HR, Operations")
    key_ai_capabilities = st.text_area("3. Key AI Capabilities", placeholder="e.g., Agentic AI, ML, OCR, NLP, Anomaly Detection")
    primary_value_proposition = st.text_area("4. Primary Value Proposition", placeholder="e.g., improved cost forecasting, compliance, operational efficiency")
    key_metrics_tracked = st.text_area("5. Key Metrics Tracked", placeholder="e.g., processing time, compliance %, operational cost, accuracy")

    submitted = st.form_submit_button("Generate Prototype Documentation")

    if submitted:
        if not all([demo_name, functions_addressed, key_ai_capabilities, primary_value_proposition, key_metrics_tracked]):
            st.error("Please fill in all the fields to generate the documentation.")
            st.session_state.pdf_path = None # Reset pdf_path on error
        else:
            st.info("Generating documentation... This may take a few moments.")
            try:
                st.session_state.pdf_path = run_multi_agent_system(
                    demo_name=demo_name,
                    functions_addressed=functions_addressed,
                    key_ai_capabilities=key_ai_capabilities,
                    primary_value_proposition=primary_value_proposition,
                    key_metrics_tracked=key_metrics_tracked
                )
                st.success("Documentation generated successfully!")
            except Exception as e:
                st.error(f"An error occurred during documentation generation: {e}")
                st.exception(e)
                st.session_state.pdf_path = None # Reset pdf_path on error

# Display download button outside the form, only if pdf_path is available
if st.session_state.pdf_path:
    with open(st.session_state.pdf_path, "rb") as f:
        st.download_button(
            label="Download PDF",
            data=f.read(),
            file_name=os.path.basename(st.session_state.pdf_path),
            mime="application/pdf"
        )
