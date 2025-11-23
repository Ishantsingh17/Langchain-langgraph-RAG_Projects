
import streamlit as st
import json
import time
import random

def generate_response(prompt, model, temperature):
    # Simulate LLM response generation
    input_tokens = len(prompt.split())
    output_tokens = random.randint(50, 250)
    total_tokens = input_tokens + output_tokens
    latency_ms = random.randint(500, 2500)
    
    response_text = f"This is a simulated response to the prompt: '{prompt}' with a temperature of {temperature} using the {model} model."

    reasoning_trace = [
        f"Step 1: Detected prompt intent for '{prompt[:20]}...'.",
        "Step 2: Recalled relevant information about the topic.",
        "Step 3: Structured the answer in a concise and informative way."
    ]

    prompt_quality_score = random.randint(6, 10)
    prompt_quality_comment = "Well-phrased but could specify desired length or tone."
    prompt_quality_suggestion = f"Can you summarize '{prompt[:30]}...' in 100 words or fewer?"

    response_analysis_highlight = "The model used simulated knowledge and kept the summary within a single paragraph."
    response_analysis_notes = "Balanced factual reporting with brevity."

    return {
        "model": model,
        "prompt": prompt,
        "response": response_text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "latency_ms": latency_ms,
        "reasoning_trace": reasoning_trace,
        "prompt_quality": {
            "score": prompt_quality_score,
            "comment": prompt_quality_comment,
            "suggestion": prompt_quality_suggestion
        },
        "response_analysis": {
            "highlight": response_analysis_highlight,
            "notes": response_analysis_notes
        }
    }

st.set_page_config(layout="wide")

# --- Modern CSS for UI Improvement ---
# Note: This CSS targets Streamlit's internal component classes.
# These class names can be unstable and may change with future Streamlit updates,
# potentially affecting the app's styling.
css = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

    body, .stApp {
        font-family: 'Inter', sans-serif;
        background-color: #f0f2f6;
    }

    h1 {
        font-family: 'Inter', sans-serif;
        font-weight: 700;
        color: #1E3A8A;
        text-align: center;
        padding-bottom: 20px;
    }

    h2 {
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        color: #1E3A8A;
        border-bottom: 2px solid #DBEAFE;
        padding-bottom: 10px;
        margin-top: 20px;
    }
    
    h3 {
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        color: #1D4ED8;
    }

    /* --- Result Columns/Cards --- */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Style the container created with st.container(border=True) */
    .st-emotion-cache-1fplz1e {
        background-color: #ffffff;
        border-radius: 15px !important;
        padding: 25px !important;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
        transition: transform 0.3s ease-in-out, box-shadow 0.3s ease-in-out;
        border: 1px solid transparent !important;
        animation: fadeIn 0.5s ease-out forwards;
    }

    .st-emotion-cache-1fplz1e:hover {
        transform: translateY(-10px);
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
        border-color: #3B82F6 !important; /* Blue-500 */
    }

    /* --- Buttons --- */
    .stButton>button {
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        border-radius: 8px;
        border: 2px solid #1E3A8A;
        background-color: #1E3A8A;
        color: white;
        padding: 12px 24px;
        transition: all 0.3s ease-in-out;
        box-shadow: 0 4px 6px rgba(24, 58, 138, 0.2);
    }

    .stButton>button:hover {
        background-color: #ffffff;
        color: #1E3A8A;
        transform: scale(1.05);
        box-shadow: 0 6px 12px rgba(24, 58, 138, 0.3);
    }
    
    .stButton>button:active {
        transform: scale(0.98);
    }

    /* --- Metrics --- */
    .stMetric {
        background-color: #F9FAFB;
        border-left: 5px solid #3B82F6; /* Blue-500 */
        padding: 1.5rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        transition: background-color 0.3s;
    }
    .stMetric:hover {
        background-color: #EFF6FF; /* Blue-100 */
    }
    
    /* --- Text Area & Input --- */
    .stTextArea textarea, .stTextInput input {
        border-radius: 8px;
        border: 1px solid #D1D5DB; /* Gray-300 */
        transition: border-color 0.3s, box-shadow 0.3s;
    }
    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: #3B82F6; /* Blue-500 */
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2);
    }
    
    /* --- Info Box --- */
    .stAlert {
        border-radius: 8px;
        border-left: 4px solid #3B82F6;
        background-color: #EFF6FF;
    }

</style>
"""
st.markdown(css, unsafe_allow_html=True)


st.title("Prompt Engineering Playground")

# Top Section: Input
with st.container(border=True):
    st.header("Input")
    model = st.selectbox("Select Model", ["gemma-2-27b-it", "gemini-1.5-pro", "claude-3-opus"])
    temperature = st.slider("Temperature", 0.0, 1.0, 0.7)

    if 'prompts' not in st.session_state:
        st.session_state.prompts = [""]

    def add_prompt():
        st.session_state.prompts.append("")

    for i in range(len(st.session_state.prompts)):
        st.session_state.prompts[i] = st.text_area(f"Prompt {i+1}", st.session_state.prompts[i], key=f"prompt_{i}")

    col1, col2 = st.columns([1,10])
    with col1:
        st.button("Add Prompt", on_click=add_prompt)


if st.button("Run & Compare"):
    st.header("Results")
    
    responses = []
    for prompt in st.session_state.prompts:
        if prompt:
            with st.spinner(f"Generating response for: '{prompt[:30]}...'"):
                response = generate_response(prompt, model, temperature)
                responses.append(response)

    if responses:
        cols = st.columns(len(responses))
        for i, resp in enumerate(responses):
            with cols[i]:
                # Using st.container with border=True to create a card effect
                with st.container(border=True):
                    st.subheader(f"Response for Prompt {i+1}")
                    
                    st.text_area("Prompt", resp["prompt"], disabled=True, key=f"prompt_text_{i}")

                    # Metrics in a row
                    m_cols = st.columns(3)
                    with m_cols[0]:
                        st.metric("Token Cost", f"{resp['total_tokens']}")
                    with m_cols[1]:
                        st.metric("Latency", f"{resp['latency_ms']} ms")
                    with m_cols[2]:
                        st.metric("Quality", f"{'⭐' * resp['prompt_quality']['score']}")

                    st.text_area("Full Model Response ✍️", resp["response"], height=200, disabled=True, key=f"response_text_{i}")
                    
                    st.markdown("**Reasoning Trace**")
                    for step in resp["reasoning_trace"]:
                        st.write(step)
                    
                    if resp["prompt_quality"]["suggestion"]:
                        st.markdown("**Suggested Prompt Improvement**")
                        st.info(resp["prompt_quality"]["suggestion"])

                    with st.expander("Show JSON Output"):
                        st.json(resp)
    else:
        st.warning("Please enter at least one prompt.")
