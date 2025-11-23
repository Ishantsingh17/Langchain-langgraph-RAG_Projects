from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
from langchain_community.llms import Ollama # Using Ollama for a free, local LLM

from agents.research_agent import ResearchAgent, duckduckgo_search
from agents.capability_enhancer_agent import CapabilityEnhancerAgent
from agents.document_generator_agent import DocumentGeneratorAgent

class AgentState(TypedDict):
    demo_name: str
    functions_addressed: str
    key_ai_capabilities: str
    primary_value_proposition: str
    key_metrics_tracked: str
    research_findings: str
    enhancement_suggestions: str
    pdf_filepath: str

# Initialize LLM (using Ollama as a placeholder for a free, local LLM)
# IMPORTANT: Ensure Ollama is running and you have pulled a model, e.g., by running:
# ollama serve
# ollama pull llama2
llm = Ollama(model="gemma3:4b") # Using the model specified by the user

# Initialize Agents
research_agent = ResearchAgent(llm)
capability_enhancer_agent = CapabilityEnhancerAgent(llm)
document_generator_agent = DocumentGeneratorAgent()

# Define the graph
workflow = StateGraph(AgentState)

# Define nodes
def call_research_agent(state: AgentState):
    print("---CALLING RESEARCH AGENT---")
    query = f"Industry trends, pain points, success stories, compliance issues, tech stack examples for AI application: {state['demo_name']} addressing {state['functions_addressed']} with {state['key_ai_capabilities']} capabilities."
    research_chain = research_agent.get_research_chain()
    research_findings = research_chain.invoke({"query": query})
    return {"research_findings": research_findings}

def call_capability_enhancer_agent(state: AgentState):
    print("--CALLING CAPABILITY ENHANCER AGENT--")
    enhancement_chain = capability_enhancer_agent.get_enhancement_chain()
    enhancement_suggestions = enhancement_chain.invoke({
        "demo_name": state['demo_name'],
        "functions_addressed": state['functions_addressed'],
        "key_ai_capabilities": state['key_ai_capabilities'],
        "primary_value_proposition": state['primary_value_proposition'],
        "key_metrics_tracked": state['key_metrics_tracked'],
        "research_findings": state['research_findings']
    })
    return {"enhancement_suggestions": enhancement_suggestions}

def call_document_generator_agent(state: AgentState):
    print("---CALLING DOCUMENT GENERATOR AGENT---")
    output_filepath = f"./{state['demo_name'].replace(' ', '_').lower()}_prototype_documentation.pdf"
    pdf_filepath = document_generator_agent.generate_document(
        demo_name=state['demo_name'],
        functions_addressed=state['functions_addressed'],
        key_ai_capabilities=state['key_ai_capabilities'],
        primary_value_proposition=state['primary_value_proposition'],
        key_metrics_tracked=state['key_metrics_tracked'],
        research_findings=state['research_findings'],
        enhancement_suggestions=state['enhancement_suggestions'],
        output_filepath=output_filepath
    )
    return {"pdf_filepath": pdf_filepath}

# Add nodes to the workflow
workflow.add_node("research", call_research_agent)
workflow.add_node("enhance_capabilities", call_capability_enhancer_agent)
workflow.add_node("generate_document", call_document_generator_agent)

# Set up edges
workflow.set_entry_point("research")
workflow.add_edge("research", "enhance_capabilities")
workflow.add_edge("enhance_capabilities", "generate_document")
workflow.add_edge("generate_document", END)

# Compile the graph
app = workflow.compile()

# To run the system from app.py
def run_multi_agent_system(demo_name, functions_addressed, key_ai_capabilities, primary_value_proposition, key_metrics_tracked):
    initial_state = AgentState(
        demo_name=demo_name,
        functions_addressed=functions_addressed,
        key_ai_capabilities=key_ai_capabilities,
        primary_value_proposition=primary_value_proposition,
        key_metrics_tracked=key_metrics_tracked,
        research_findings="", # Will be populated by research agent
        enhancement_suggestions="", # Will be populated by enhancer agent
        pdf_filepath="" # Will be populated by document generator
    )
    final_state = app.invoke(initial_state)
    return final_state['pdf_filepath']