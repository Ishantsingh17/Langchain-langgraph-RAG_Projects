from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

class CapabilityEnhancerAgent:
    def __init__(self, llm):
        self.llm = llm

    def get_enhancement_chain(self):
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an AI system architect. Your role is to suggest advanced AI/ML features, better deployment models, AI patterns (e.g., XAI, AutoML, RAG, RLHF), and suitable tech stacks based on the initial research and user inputs. Think creatively and provide concrete suggestions."),
            ("user", "Initial AI application concept: {demo_name}\nFunctions Addressed: {functions_addressed}\nKey AI Capabilities: {key_ai_capabilities}\nPrimary Value Proposition: {primary_value_proposition}\nKey Metrics Tracked: {key_metrics_tracked}\n\nResearch findings: {research_findings}\n\nBased on this, suggest advanced features, deployment models, AI patterns, and a suitable tech stack.")
        ])
        return prompt | self.llm | StrOutputParser()
