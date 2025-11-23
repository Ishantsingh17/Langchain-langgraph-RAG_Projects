from typing import Annotated
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langchain_core.tools import tool
import os

# --- 1. SETUP ENVIRONMENT ---
load_dotenv()
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_API_KEY")

llm = ChatGroq(model="llama-3.1-8b-instant")

# --- 2. DEFINE AGENT STATE AND TOOLS ---
class supervisorState(MessagesState):
    """State for the multi-Agent System"""
    next_agent: str
    # FIX #1: Corrected the typo from "reasearch_data" to "research_data"
    research_data: str
    analysis: str
    final_report: str
    current_task: str
    

@tool
def tavily_search(query: str) -> list: # It's good practice to update the return type hint
    """
    Searches the Tavily search engine for information on a given query.
    """
    search = TavilySearch(max_results=5)
    results = search.invoke(query)
    
    # FIX: Return the original list of dictionaries, not a string.
    return results

# --- 3. DEFINE AGENT AND SUPERVISOR LOGIC ---
def create_supervisor_chain():
    """Creates the supervisor decision chain."""
    supervisor_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a supervisor managing a team of agents:
        1. Researcher - Gathers information and data
        2. Analyst - Analyzes data and provides insights
        3. Writer - Creates reports and summaries
        
        Based on the current state and conversation, decide which agent should work next.
        If the task is complete, respond with 'DONE'.
        
        Current state:
        - Has research data: {has_research}
        - Has analysis: {has_analysis}
        - Has report: {has_report}
        
        Respond with ONLY the agent name (researcher/analyst/writer) or 'DONE'."""),
        ("human", "{task}")
    ])
    return supervisor_prompt | llm

def supervisor_agent(state: supervisorState) -> dict:
    """Supervisor decides the next agent using Groq LLM."""
    print("---SUPERVISOR---")
    
    # FIX #2: Corrected the task handling logic.
    # On the first run, get the task from the input message.
    # On subsequent runs, use the task already saved in the state to avoid confusion.
    if not state.get("current_task"):
        task = state["messages"][-1].content
    else:
        task = state["current_task"]

    has_research = bool(state.get("research_data"))
    has_analysis = bool(state.get("analysis"))
    has_report = bool(state.get("final_report"))

    chain = create_supervisor_chain()
    decision = chain.invoke({
        "task": task,
        "has_research": has_research,
        "has_analysis": has_analysis,
        "has_report": has_report
    })
    
    decision_text = decision.content.strip().lower()
    print(f"Supervisor decision: {decision_text}")

    if "done" in decision_text or has_report:
        next_agent = "end"
        supervisor_msg = "Supervisor: All tasks complete! Great work team."
    elif "researcher" in decision_text or not has_research:
        next_agent = "researcher"
        supervisor_msg = "Supervisor: Let's start with research. Assigning to Researcher...."
    elif "analyst" in decision_text or (has_research and not has_analysis):
        next_agent = "analyst"
        supervisor_msg = "Supervisor: Research done, time for Analysis. Assigning to Analyst..."
    elif "writer" in decision_text or (has_analysis and not has_report):
        next_agent = "writer"
        supervisor_msg = "Supervisor: Analysis complete. Let's create the report. Assigning to Writer...."
    else:
        next_agent = "end"
        supervisor_msg = "Supervisor: Task seems complete."

    return {
        "messages": [AIMessage(content=supervisor_msg)],
        "next_agent": next_agent,
        "current_task": task
    }

def research_agent(state: supervisorState) -> dict:
    """
    Researches the topic of the current task, cleans the data, and returns the findings.
    """
    print("---RESEARCHER AGENT---")
    task = state['current_task']
    
    # search_results is a dictionary
    search_results = tavily_search.invoke({"query": task})
    
    # --- DATA CLEANING ---
    # FIX: Access the list inside the 'results' key of the dictionary
    cleaned_data = "\n\n".join([result['content'] for result in search_results['results']])
    
    return {
        "research_data": cleaned_data
    }
    

def analyst_agent(state: supervisorState) -> dict:
    """Analyzes the research data and provides insights."""
    print("---ANALYST AGENT---")
    task = state['current_task']
    research_data = state['research_data']
    
    analysis_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a senior data analyst. Your job is to analyze the provided research data and extract key insights, facts, and figures related to the user's main task."),
        ("human", "Main Task: {task}\n\nResearch Data:\n{research_data}\n\nPlease provide a concise analysis of the key points.")
    ])
    
    analysis_chain = analysis_prompt | llm
    analysis_result = analysis_chain.invoke({"task": task, "research_data": research_data})
    
    return {"analysis": analysis_result.content}

def writer_agent(state: supervisorState) -> dict:
    """Writes the final report based on the research and analysis."""
    print("---WRITER AGENT---")
    task = state['current_task']
    research_data = state['research_data']
    analysis = state['analysis']
    
    writer_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a professional report writer. Your task is to create a well-structured and comprehensive final report based on the provided research data and analysis, addressing the user's original request."),
        ("human", "Original Request: {task}\n\nResearch Data Summary:\n{research_data}\n\nKey Analysis & Insights:\n{analysis}\n\nPlease compose the final report.")
    ])
    
    writer_chain = writer_prompt | llm
    final_report = writer_chain.invoke({"task": task, "research_data": research_data, "analysis": analysis})
    
    return {"final_report": final_report.content}

# --- 4. BUILD AND RUN THE GRAPH ---
workflow = StateGraph(supervisorState)

workflow.add_node("supervisor", supervisor_agent)
workflow.add_node("researcher", research_agent)
workflow.add_node("analyst", analyst_agent)
workflow.add_node("writer", writer_agent)

def route(state: supervisorState) -> str:
    return state["next_agent"]

workflow.set_entry_point("supervisor")
workflow.add_conditional_edges("supervisor", route, {
    "researcher": "researcher",
    "analyst": "analyst",
    "writer": "writer",
    "end": END
})

workflow.add_edge("researcher", "supervisor")
workflow.add_edge("analyst", "supervisor")
workflow.add_edge("writer", "supervisor")

app = workflow.compile()

# --- RUN THE APPLICATION ---
if __name__ == "__main__":
    initial_input = {
        "messages": [HumanMessage(content="What is the current status of the Indian economy in August 2025, and what are the key predictions for the next fiscal year?")]
    }

    for step in app.stream(initial_input, {"recursion_limit": 15}):
        # 'step' is a dictionary where the key is the node name and the value is the output
        print(list(step.keys())[0], ':', list(step.values())[0])
        print("---")