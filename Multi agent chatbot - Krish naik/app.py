#tools
from langchain_community.tools import ArxivQueryRun,WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper,ArxivAPIWrapper, arxiv
from langchain_community.tools.tavily_search import TavilySearchResults
from dotenv import load_dotenv
load_dotenv()
import os



api_wrapper_arxiv = ArxivAPIWrapper(top_k_results=2,doc_content_chars_max=500)
arxiv_tool = ArxivQueryRun(api_wrapper=api_wrapper_arxiv,description="Query the arxiv for the latest research papers")
#print(arxiv_tool.name)

#result = arxiv_tool.invoke("Attention is all you need")
#print(result)

os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_API_KEY")
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")

tavily_tool = TavilySearchResults(max_results=2)
# result = tavily_tool.invoke("What is the capital of France?")
# print(result)

#Combine all these tools
tools = [arxiv_tool,tavily_tool]

#Initialize the model
from langchain_groq import ChatGroq
llm=ChatGroq(model_name="llama3-8b-8192")
# test=llm.invoke("what is AI?")
# print(test)

#combining LLM with Tools
llm_with_tools = llm.bind_tools(tools)
# test=llm_with_tools.invoke("What is the capital of France?")
# print(test)


#workflow
from typing_extensions import TypedDict #define the state of the workflow
from langchain_core.messages import AnyMessage #Human message or AI message
from typing import Annotated #labelling
from langgraph.graph import add_messages #reducers in langgraph
from IPython.display import Image,display
from langgraph.graph import StateGraph,START,END
from langgraph.prebuilt import ToolNode
from langgraph.prebuilt import tools_condition




class State(TypedDict):
   messages:Annotated[list[AnyMessage],add_messages]


#Node defination
def tool_calling_llm(state:State):
   return {"messages":llm_with_tools.invoke(state["messages"])}

#Build Graph
builder=StateGraph(State)
builder.add_node("tool_calling_llm",tool_calling_llm)
builder.add_node("tools",ToolNode(tools))

#Edges
builder.add_edge(START, "tool_calling_llm")
builder.add_conditional_edges(
   "tool_calling_llm",
   #if the latest message (result) from assistant is a tool call -> tools_condtion routes to tool
   #if the latest message(result) from assistant is not a tool call -> tools_condtion routes to END
   tools_condition
)
builder.add_edge("tools",END)
graph=builder.compile()
# with open("graph.png", "wb") as f:
#     f.write(graph.get_graph().draw_mermaid_png())
# print("Graph image saved as graph.png")

message =graph.invoke({"messages":"Hi my name is Ishant"})
for m in message["messages"]:
   print(m.pretty_print())






