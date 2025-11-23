from langchain_core.tools import tool
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# Initialize DuckDuckGo Search
search = DuckDuckGoSearchAPIWrapper()

@tool
def duckduckgo_search(query: str):
    """Searches the web using DuckDuckGo for the given query."""
    return search.run(query)

class ResearchAgent:
    def __init__(self, llm):
        self.llm = llm

    def get_research_chain(self):
        # Define a chain that first performs the search and then summarizes the results using the LLM
        search_chain = RunnablePassthrough.assign(
            search_results=RunnablePassthrough.assign(query=lambda x: x["query"]) | duckduckgo_search
        )

        summarize_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a research assistant. Summarize the following search results concisely and extract the most relevant information for an AI application prototype documentation. Focus on industry trends, pain points, success stories, compliance issues, and tech stack examples."),
            ("user", "Search Query: {query}\n\nSearch Results: {search_results}")
        ])

        return search_chain | summarize_prompt | self.llm | StrOutputParser()

# Example usage (for testing purposes)
if __name__ == "__main__":
    # This part will be replaced by actual LLM integration
    # For now, we'll use a placeholder or a mock LLM
    class MockLLM:
        def invoke(self, prompt):
            # Simulate summarization
            if "Search Results:" in prompt.messages[-1].content:
                return "Mocked summarized research result based on search results."
            return "Mocked direct research result."

    llm = MockLLM() # Replace with actual LLM
    research_agent = ResearchAgent(llm)
    chain = research_agent.get_research_chain()
    print(chain.invoke({"query": "latest trends in AI in finance"}))