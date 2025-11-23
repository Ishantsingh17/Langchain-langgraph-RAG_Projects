from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.schema.runnable import RunnablePassthrough
from langchain.schema.output_parser import StrOutputParser
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from src.config import (
    LLM_MODEL_NAME,
    GOOGLE_API_KEY,
    VECTOR_STORE_PATH,
    EMBEDDING_MODEL_NAME,
)

# --- Role-Based Prompt Templates ---
PROMPT_TEMPLATES = {
    "Manager": """
    **Role**: You are a management-focused AI assistant.
    **Task**: Summarize the following context for a manager, focusing on metrics, project delivery, and blockers.
    **Context**:
    {context}
    **Question**: {question}
    **Answer**:
    """,
    "Developer": """
    **Role**: You are a developer-focused AI assistant.
    **Task**: Summarize the following context for a developer, focusing on task status, pull requests, and technical issues.
    **Context**:
    {context}
    **Question**: {question}
    **Answer**:
    """,
    "QA": """
    **Role**: You are a QA-focused AI assistant.
    **Task**: Summarize the following context for a QA engineer, focusing on test case progress and bug reports.
    **Context**:
    {context}
    **Question**: {question}
    **Answer**:
    """,
}

def get_rag_chain(role="Manager"):
    """Builds and returns a RAG chain for a specific role."""
    # 1. Load Vector Store
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
    vector_store = FAISS.load_local(VECTOR_STORE_PATH, embeddings, allow_dangerous_deserialization=True)
    retriever = vector_store.as_retriever()

    # 2. Configure LLM
    llm = ChatGoogleGenerativeAI(model=LLM_MODEL_NAME, google_api_key=GOOGLE_API_KEY)

    # 3. Create Prompt Template
    prompt_template = PROMPT_TEMPLATES.get(role, PROMPT_TEMPLATES["Manager"])
    prompt = PromptTemplate(
        template=prompt_template, input_variables=["context", "question"]
    )

    # 4. Build RAG Chain
    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain
