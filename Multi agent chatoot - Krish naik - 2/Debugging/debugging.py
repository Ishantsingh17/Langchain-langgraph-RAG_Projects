from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

# Import HumanMessage to correctly format the input
from langchain_core.messages import BaseMessage, HumanMessage
import os
from dotenv import load_dotenv

load_dotenv()
groq_api_key = os.getenv("groq_api_key")
langsmith_api_key = os.getenv("langsmith_api_key")
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = langsmith_api_key

from langchain_groq import ChatGroq

# --- FIX 1: Switched to the more powerful Llama 3 70B model ---
llm = ChatGroq(model="llama3-70b-8192", groq_api_key=groq_api_key, temperature=0)

class State(TypedDict):
    messages: Annotated[list, add_messages]
def make_tool_graph():

    from langchain_core.tools import tool
    @tool
    def add(a: float, b: float) -> float:
        """Add two numbers together"""
        return a + b

    tools = [add]
    llm_with_tools = llm.bind_tools(tools)

    def call_llm_model(state: State):
        return {"messages": [llm_with_tools.invoke(state["messages"])]}

    builder = StateGraph(State)
    builder.add_node("llm_with_tools", call_llm_model)
    builder.add_node("tools", ToolNode(tools))

    builder.add_edge(START, "llm_with_tools")
    builder.add_conditional_edges("llm_with_tools", tools_condition)
    builder.add_edge("tools", "llm_with_tools")

    graph = builder.compile()

    return graph

    # --- FIX 2: Correctly formatted the input message and query ---
    # The input message should be in a list and wrapped in a HumanMessage object.
    #response = graph.invoke({"messages": [HumanMessage(content="what is 5 plus 13?")]})

# Print the final, human-readable answer from the AI
#print(response["messages"][-1].content)
tool_agent=make_tool_graph()