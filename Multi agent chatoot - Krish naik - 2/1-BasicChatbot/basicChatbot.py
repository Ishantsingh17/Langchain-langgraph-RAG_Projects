#Build a Chatbot using LangGraph(Graph API)

from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

class State(TypedDict):
    messages: Annotated[list[str], add_messages]



import os
from dotenv import load_dotenv
load_dotenv()


from langchain_groq import ChatGroq
from langchain.chat_models import init_chat_model

llm=ChatGroq(model_name="llama3-8b-8192",api_key=os.getenv("GROQ_API_KEY"))


## Node Functionality
def chatbot(state:State):
    return {"messages": [llm.invoke(state["messages"])]}

graph_builder = StateGraph(State)

## Adding Nodes
graph_builder.add_node("llmchatbot",chatbot)

## Adding Edges
graph_builder.add_edge(START, "llmchatbot")
graph_builder.add_edge("llmchatbot", END)

graph=graph_builder.compile()

#visualize the graph - this code is for Jupiter Notebook
# from IPython.display import Image,display
# try:
#     display(Image(graph.get_graph().draw_mermaid_png()))
# except Exception as e:
#     pass

result=graph.invoke({"messages": ["Hello, how are you?"]})
# for m in result["messages"]:
#     print(m.pretty_print())

# for event in graph.stream({"messages": ["Hello, how are you?"]}):
#     for value in event.values():
#         print(value["messages"][-1].pretty_print())


# CHATBOT WITH TOOLS

from langchain_tavily import TavilySearch
tool=TavilySearch(max_results=2)

# x=tool.invoke("what is langgraph?")
# print(x["results"][0]["content"])

#custom function
def multiply(a:int,b:int)->int:
    """_summary_
    Args:
        a:int :first int
        b:int :second int
    Returns:
        int :product of a and b
    """ 
    return a*b
    
tools=[tool,multiply]
llm_with_tools=llm.bind_tools(tools)

from langgraph.prebuilt import ToolNode
from langgraph.prebuilt import tools_condition
builder=StateGraph(State)

##Node Functionality
def tool_calling_llm(state:State):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

builder.add_node("tool_calling_llm",tool_calling_llm)
builder.add_node("tools",ToolNode(tools))

#Add Edges
builder.add_edge(START, "tool_calling_llm")
builder.add_conditional_edges(
    "tool_calling_llm",
    tools_condition
)
builder.add_edge("tools","tool_calling_llm")
builder.add_edge("tool_calling_llm",END)




# response=graph1.invoke({"messages": ["Recent AI news?"]})
# print(response["messages"][-1].pretty_print())

# response=graph1.invoke({"messages": ["what are recent AI news and what is 2 multiplied by 3?"]})
# for m in response["messages"]:
#     print(m.pretty_print())


## These LLM responses doesn't Remember the previous conversation, for that we need to use checkpoint memory
# from langgraph.checkpoint.memory import MemorySaver

# memory=MemorySaver()

# graph1=builder.compile(checkpointer=memory)


# config={"configurable": {"thread_id": "1"}}
# response=graph1.invoke({"messages": ["Hi, my name is Ishant"]},config=config)
# print(response["messages"][-1].pretty_print())

# response1=graph1.invoke({"messages": ["Hi, Do you remember my name?"]},config=config)
# print(response1["messages"][-1].pretty_print())



#streaming
from langgraph.checkpoint.memory import MemorySaver
memory=MemorySaver()


def superbot(state:State):
    return {"messages": [llm.invoke(state["messages"])]}
    
builder=StateGraph(State)
builder.add_node("superbot",superbot)
builder.add_edge(START,"superbot")
builder.add_edge("superbot",END)

graph_builder=builder.compile(checkpointer=memory)
#config={"configurable": {"thread_id": "1"}}
# for chunk in graph_builder.stream({"messages": ["Hi, my name is Ishant"]},config,stream_mode="updates"):
#     print(chunk)
# config={"configurable": {"thread_id": "2"}}
# for chunk in graph_builder.stream({"messages": ["Hi, my name is Ishant"]},config,stream_mode="values"):
#     print(chunk)
# print(response["messages"][-1].pretty_print())


#Human in the loop

from langgraph.types import interrupt,Command
from langchain_core.tools import tool

@tool
def human_assistance(query:str)->str:
    """Request Assistance from a human"""
    human_response=interrupt({"query":query})
    return human_response["data"]

tavily1=TavilySearch(max_results=2)
tools1=[human_assistance,tavily1]
llm_with_tools1=llm.bind_tools(tools1)

def human_assistance_llm(state:State):
    return {"messages": [llm_with_tools1.invoke(state["messages"])]}


    return {"messages":[messages]}

graph_builder1=StateGraph(State)
graph_builder1.add_node("human_assistance_llm",human_assistance_llm)
graph_builder1.add_node("tools1",ToolNode(tools1))
graph_builder1.add_edge(START,"human_assistance_llm")
graph_builder1.add_edge("human_assistance_llm","tools1")
graph_builder1.add_edge("tools1","human_assistance_llm")
graph_builder1.add_edge("human_assistance_llm",END)


graph_new=graph_builder1.compile()
response=graph_new.invoke({"messages": ["what is the AI news?"]})
print(response["messages"][-1].pretty_print())











    
    
    
    
    








