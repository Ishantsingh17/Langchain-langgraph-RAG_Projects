##Simple multi Agent Architecture
from typing import Annotated
from dotenv import load_dotenv
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END , MessagesState
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage , AIMessage, SystemMessage
from langchain_groq import ChatGroq
from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from langgraph.prebuilt import ToolNode
from langgraph.prebuilt import tools_condition
from langchain_core.tools import tool

import os
from dotenv import load_dotenv
load_dotenv()

os.environ["groq_api_key"]=os.getenv("groq_api_key")

#define the state

class AgentState(MessagesState):
    next_agent:str

@tool
def search_web(query:str)->str:
    """Searches the web for up-to-date information on a given query."""
    search=TavilySearchResults(max_results=3)
    results=search.invoke(query)
    return str(results)

@tool
def write_summary(content:str)->str:
    """Write summary of the provided content"""
    summary=f"Summary of findings:\n\n{content[:500]}"
    return summary

llm = ChatGroq(model="llama-3.1-8b-instant")

#defining Agent functioning

def research_agent(state: AgentState):

    """Research agent that searches for Information"""

    messages=state["messages"]

    #add system message for context
    system_msg=SystemMessage(content="You are a research assistant. use the search_web tool to find the information about the user's request")

    #call LLM with tools
    researcher_llm=llm.bind_tools([search_web])
    response=researcher_llm.invoke([system_msg]+messages)

    #return the response and route to writer

    return{
        "messages":[response],
        "next_agent":"writer"
    }
def writer_agent(state: AgentState):
    """Writer agent that summarizes the content found by the researcher."""
    print("---EXECUTING WRITER AGENT---")
    last_message_content = state["messages"][-1].content
    
    system_msg = SystemMessage(content="You are a summary writer. Your goal is to create a concise summary of the provided content using the write_summary tool.")
    
    writer_llm = llm.bind_tools([write_summary])
    
    # --- CORRECTED PROMPT ---
    # The system message already tells the LLM its goal.
    # The human message should just provide the content it needs to work on.
    writer_prompt = [
        system_msg,
        HumanMessage(content=last_message_content) 
    ]
    # --- END CORRECTION ---

    response = writer_llm.invoke(writer_prompt)
    
    return {
        "messages": [response],
        "next_agent": "END"
    }






#build graph
workflow=StateGraph(AgentState)
tool_node = ToolNode([search_web, write_summary])
workflow.add_node("researcher",research_agent)
workflow.add_node("tool_executer",tool_node)
workflow.add_node("writer",writer_agent)

def router(state: AgentState):
    """
    This router first checks for tool calls. If none, it checks for a
    next agent. If none, it ends the graph.
    """
    last_message = state["messages"][-1]

    # The corrected check:
    # First, safely check if the last message HAS the 'tool_calls' attribute
    # Then, check if it's not empty.
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tool_executer"

    # The rest of your router logic is correct
    if "next_agent" in state and state["next_agent"]:
        # You can optionally clear the next_agent field after reading it
        # next_agent = state.pop("next_agent")
        # return next_agent
        return state["next_agent"]
        
    return "END"

workflow.set_entry_point("researcher")

# From any agent, the router decides where to go
workflow.add_conditional_edges(
    "researcher",
    router,
    {"tool_executer": "tool_executer", "writer": "writer", "END": END}
)
workflow.add_conditional_edges(
    "writer",
    router,
    {"tool_executer": "tool_executer", "END": END}
)

# CRUCIAL: After the tool runs, go back to an agent, not the END
# The router sends the flow back to the appropriate agent to use the tool's output
workflow.add_conditional_edges(
    "tool_executer",
    router,
    {"researcher": "researcher", "writer": "writer", "END": END}
)

app=workflow.compile()

initial_input = {
    "messages": [HumanMessage(content="What is Warp.dev? Explain its key features.")]
}

# Run the graph by calling invoke() with the input
final_state = app.invoke(initial_input)

# The result is the final state of the graph. 
# The answer will be in the last message.
print(final_state['messages'][-1].content)












