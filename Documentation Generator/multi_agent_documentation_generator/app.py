import streamlit as st
from langgraph.graph import StateGraph, END # Corrected class name to StateGraph
from agents import ResearchAgent, CapabilityEnhancementAgent, DocumentationGeneratorAgent, AgentState

def research_node(state: AgentState):
    research_agent = ResearchAgent()
    research_findings = research_agent.run(state["user_input"])
    state["research_findings"] = research_findings
    return state

def capability_enhancement_node(state: AgentState):
    capability_agent = CapabilityEnhancementAgent()
    capability_enhancements = capability_agent.run(state["user_input"], state["research_findings"])
    state["capability_enhancements"] = capability_enhancements
    return state

def documentation_generator_node(state: AgentState):
    doc_agent = DocumentationGeneratorAgent()
    documentation = doc_agent.run(state["user_input"], state["research_findings"], state["capability_enhancements"])
    state["documentation"] = documentation
    return state

def main():
    st.set_page_config(page_title="Multi-Agent AI Chatbot System for Enterprise Project Documentation", page_icon="🤖")
    st.title("Multi-Agent AI Chatbot System for Enterprise Project Documentation")

    with st.form("project_form"):
        demo = st.text_input("Demo (e.g., 'Automated Payroll System')")
        functions_addressed = st.text_input("Functions Addressed (e.g., 'Finance, HR')")
        key_ai_capabilities = st.text_input("Key AI Capabilities (e.g., 'NLP, OCR, Agentic AI')")
        primary_value_proposition = st.text_input("Primary Value Proposition (e.g., 'cost saving, compliance')")
        key_metrics_tracked = st.text_input("Key Metrics Tracked (e.g., 'cycle time, accuracy, ROI')")

        submitted = st.form_submit_button("Generate Documentation")

        if submitted:
            st.success("Generating documentation...")
            
            user_input = {
                "demo": demo,
                "functions_addressed": functions_addressed,
                "key_ai_capabilities": key_ai_capabilities,
                "primary_value_proposition": primary_value_proposition,
                "key_metrics_tracked": key_metrics_tracked,
            }

            graph = StateGraph(AgentState)
            graph.add_node("research", research_node)
            graph.add_node("capability_enhancement", capability_enhancement_node)
            graph.add_node("documentation_generator", documentation_generator_node)

            graph.add_edge("research", "capability_enhancement")
            graph.add_edge("capability_enhancement", "documentation_generator")
            graph.add_edge("documentation_generator", END)

            graph.set_entry_point("research")
            runnable = graph.compile()

            # Correctly pass the initial state to invoke
            final_state = runnable.invoke({"user_input": user_input})

            st.write("Generated Documentation:")
            st.write(final_state["documentation"])

if __name__ == "__main__":
    main()