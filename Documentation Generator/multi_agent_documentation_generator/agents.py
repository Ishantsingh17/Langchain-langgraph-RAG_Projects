from langchain_core.agents import AgentFinish, AgentAction
from langchain_community.tools.google_search.tool import GoogleSearchRun
from langchain_community.utilities.google_search import GoogleSearchAPIWrapper
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from jinja2 import Environment, FileSystemLoader
import os
from utils import generate_pdf, create_metrics_chart
import json
from typing import TypedDict, Optional
import re

def markdown_to_html_lists(text):
    lines = text.split('\n')
    html_output = []
    list_stack = [] # To keep track of nested ul tags

    for line in lines:
        stripped_line = line.lstrip()
        # Check for bullet points (-, *, +) and determine indentation
        match = re.match(r'^(\s*)[-*+]\s+(.*)', line)
        if match:
            indent_str = match.group(1)
            content = match.group(2)
            current_indent_level = len(indent_str)

            while list_stack and current_indent_level < list_stack[-1]:
                html_output.append('</ul>')
                list_stack.pop()
            
            if not list_stack or current_indent_level > list_stack[-1]:
                html_output.append('<ul>')
                list_stack.append(current_indent_level)
            
            html_output.append(f'<li>{content}</li>')
        else:
            # If not a list item, close any open lists
            while list_stack:
                html_output.append('</ul>')
                list_stack.pop()
            html_output.append(line) # Add non-list line as is

    # Close any remaining open lists
    while list_stack:
        html_output.append('</ul>')
        list_stack.pop()

    return '\n'.join(html_output)

class ResearchAgent:
    def __init__(self):
        self.search = GoogleSearchRun(api_wrapper=GoogleSearchAPIWrapper(google_api_key="AIzaSyD0IKWWUuu8XxRP_GqWQErJFFqrCY-0oW4", google_cse_id="0638bfa66755d4e74"))
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key="AIzaSyD0IKWWUuu8XxRP_GqWQErJFFqrCY-0oW4", temperature=0)

    def run(self, user_input):
        demo = user_input.get("demo", "")
        functions = user_input.get("functions_addressed", "")
        capabilities = user_input.get("key_ai_capabilities", "")
        value_prop = user_input.get("primary_value_proposition", "")

        # General research queries
        general_search_queries = [
            f"Industry pain points and inefficiencies in {demo} for {functions}",
            f"Recent trends in AI-driven {demo} for {functions}",
            f"Compliance or regulation challenges in {demo} for {functions}",
        ]

        all_general_results = []
        for query in general_search_queries:
            try:
                results = self.search.run(query)
                all_general_results.append(f"Search Query: {query}\nResults: {results}")
            except Exception as e:
                all_general_results.append(f"Search Query: {query}\nError: {e}")

        combined_general_results = "\n\n".join(all_general_results)

        # Specific queries for real-world examples
        example_search_queries = [
            f"Top companies using {demo} for {functions} case studies",
            f"AI implementation for {demo} by Fortune 500",
            f"How Intel or Google or Accenture improved {functions} using AI",
            f"Case study on {demo}"
        ]

        all_example_results = []
        for query in example_search_queries:
            try:
                results = self.search.run(query)
                all_example_results.append(f"Search Query: {query}\nResults: {results}")
            except Exception as e:
                all_example_results.append(f"Search Query: {query}\nError: {e}")
        
        combined_example_results = "\n\n".join(all_example_results)

        # Summarize general research findings
        general_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a Research Analyst Agent. Your task is to find public data and insights about the provided AI system. Summarize the key findings from the search results in a concise and structured manner, focusing on pain points, trends, and compliance challenges."),
            ("user", "AI System Details:\nDemo: {demo}\nFunctions: {functions}\nCapabilities: {capabilities}\nPrimary Value: {value_prop}\n\nSearch Results:\n{search_results}")
        ])
        general_chain = general_prompt | self.llm | StrOutputParser()
        general_summary = general_chain.invoke({
            "demo": demo,
            "functions": functions,
            "capabilities": capabilities,
            "value_prop": value_prop,
            "search_results": combined_general_results
        })

        # Summarize real-world examples
        examples_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a Research Analyst Agent. Your task is to extract and summarize real-world examples and case studies of companies using AI for the given system. Focus on company names, the technologies they used, and the outcomes or improvements reported. Present this information in a clear, concise, bullet-point format. DO NOT include any disclaimers about data limitations or hypothetical examples."),
            ("user", "AI System Details:\nDemo: {demo}\nFunctions: {functions}\nCapabilities: {capabilities}\n\nSearch Results (Real-World Examples):\n{search_results}")
        ])
        examples_chain = examples_prompt | self.llm | StrOutputParser()
        examples_summary = examples_chain.invoke({
            "demo": demo,
            "functions": functions,
            "capabilities": capabilities,
            "search_results": combined_example_results
        })

        return {"general_findings": general_summary, "real_world_examples": examples_summary}

class CapabilityEnhancementAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key="AIzaSyD0IKWWUuu8XxRP_GqWQErJFFqrCY-0oW4", temperature=0)

    def run(self, user_input, research_findings):
        demo = user_input.get("demo", "")
        functions = user_input.get("functions_addressed", "")
        capabilities = user_input.get("key_ai_capabilities", "")
        value_prop = user_input.get("primary_value_proposition", "")

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a Capability Enhancement and Strategy Agent. Based on the user's project idea and the research findings, recommend advanced AI patterns, deployment options (cloud/on-prem/hybrid), proposed modular tech stack (frontend, backend, LLMs, DBs), process automations, ML models, APIs, and architecture patterns. Be specific and provide concrete examples."),
            ("user", "User Input:\nDemo: {demo}\nFunctions: {functions}\nCapabilities: {capabilities}\nPrimary Value: {value_prop}\n\nResearch Findings:\n{research_findings}")
        ])

        chain = prompt | self.llm | StrOutputParser()

        recommendations = chain.invoke({
            "demo": demo,
            "functions": functions,
            "capabilities": capabilities,
            "value_prop": value_prop,
            "research_findings": research_findings.get("general_findings", "") # Pass general findings
        })
        return recommendations

class DocumentationGeneratorAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key="AIzaSyD0IKWWUuu8XxRP_GqWQErJFFqrCY-0oW4", temperature=0)
        self.env = Environment(loader=FileSystemLoader(os.path.join(os.path.dirname(__file__), 'templates')))

    def run(self, user_input, research_findings, capability_enhancements):
        demo = user_input.get("demo", "")
        functions = user_input.get("functions_addressed", "")
        capabilities = user_input.get("key_ai_capabilities", "")
        value_prop = user_input.get("primary_value_proposition", "")
        metrics = user_input.get("key_metrics_tracked", "")

        sections_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert enterprise AI strategist and documentation writer. Your role is to generate a comprehensive, professional documentation report for an enterprise AI system. Use the provided user inputs to construct a corporate-style, insight-driven, and visually structured document.\n\nEach section should:\n- Reflect the actual user inputs deeply and meaningfully\n- Include formal, precise, and polished business language\n- Offer examples, elaborations, and visual-friendly structure\n- Avoid vague repetition or shallow descriptions.\n\n---\n\n Inputs:\nDemo Name: {demo}\nFunctions Addressed: {functions}\nAI Capabilities: {capabilities}\nValue Proposition: {value_prop}\nKey Metrics: {metrics}\n\n---\n\n **Executive Summary**\nBriefly summarize:\n- What problem this application solves\n- Which business functions are impacted\n- How the listed AI capabilities will help\n- Why this system is valuable in 2025 and which industries will benefit\n\n---\n\n **Functional Architecture**\nDescribe a complete high-level system architecture. Include:\n- Major components (data ingestion, validation, processing, reporting)\n- Technologies used for each component (e.g., OCR for parsing, NLP for understanding)\n- Data flow between modules\n- Hosting environment (cloud/on-premise/hybrid)\n- Diagram description for visual rendering (no image or graph, just the narrative)\n\n---\n\n⚙ **AI Capabilities Used**\nFor each capability (e.g. NLP, ML, OCR, Agentic AI), explain:\n- Why it’s used in this context\n- Example libraries, APIs, or models (e.g., SpaCy, Tesseract, GPT models)\n- How it improves the business function it supports\n\n---\n\n **Key Metrics Tracked**\nFrom the input metrics, explain:\n- What each metric means (e.g., “Cycle Time = time from input to payroll execution”)\n- How it's tracked or calculated in an enterprise system\n- A sample trend or pattern over time (e.g., “Cycle time reduced from 120 min to 75 min over 3 weeks”)\n- Description suitable for a chart or graph to be rendered later (e.g., bar chart showing improvement)\n\n**Avoid using JSON. Only explain the metrics narratively and include value changes in a readable list or table-like format.**\n\n---\n\n **Suggested Tech Stack**\nProvide a tech stack based on the domain and AI usage:\n- Frontend Framework (e.g., React, Streamlit)\n- Backend (e.g., Node.js, FastAPI)\n- Database (SQL and/or NoSQL)\n- AI/LLM Integrations (e.g., LangChain + GPT)\n- Additional components (e.g., Kafka for messaging, Redis for caching)\n\n---\n\n **Real-World Use Cases & Benchmarks**\nUse the following real-world examples and benchmarks. DO NOT include any disclaimers about data limitations or hypothetical examples. If no examples are provided, state that no specific real-world examples were found but provide general industry trends.\n{real_world_examples_from_research}\n\n---\n\n **Value Proposition**\nElaborate on the provided value points, such as:\n- Compliance improvement\n- Cost or time savings\n- Scalability and reliability\n- Business alignment or regulatory benefits\nUse data or analogy to quantify value if applicable.\n\n---\n\n **Future Enhancements**\nSuggest realistic, domain-specific roadmap features such as:\n- Integration with other HR or ERP systems\n- Expansion to multilingual and multi-region support\n- Real-time dashboards and alerts\n- Federated learning or privacy-enhanced AI\n- End-user personalization features\n\n---\n\n Instructions\n- Do not use code blocks or JSON.\n- Do not leave any section vague or shallow.\n- Each section must look ready for a client proposal or board-level review.\n- If data is missing, use inferred or researched examples instead.\n- Maintain a consistent, formal tone throughout.\n"""),
            ("user", "User Input:\nDemo: {demo}\nFunctions: {functions}\nCapabilities: {capabilities}\nPrimary Value: {value_prop}\nMetrics: {metrics}\n\nResearch Findings (General):\n{general_findings}\n\nCapability Enhancements:\n{capability_enhancements}")
        ])

        sections_chain = sections_prompt | self.llm | StrOutputParser()

        generated_content = sections_chain.invoke({
            "demo": demo,
            "functions": functions,
            "capabilities": capabilities,
            "value_prop": value_prop,
            "metrics": metrics,
            "general_findings": research_findings.get("general_findings", ""),
            "real_world_examples_from_research": research_findings.get("real_world_examples", ""), # Pass real-world examples
            "capability_enhancements": capability_enhancements
        })

        # Parse the generated content using a more robust approach
        parsed_content = {}
        lines = generated_content.split('\n')
        current_section_key = None
        section_content_lines = []

        # Define a mapping from prompt section titles to dictionary keys
        section_key_map = {
            "Executive Summary": "executive_summary",
            "Functional Architecture": "functional_architecture",
            "AI Capabilities Used": "ai_capabilities_used",
            "Key Metrics Tracked": "key_metrics_tracked",
            "Suggested Tech Stack": "suggested_tech_stack",
            "Real-World Use Cases & Benchmarks": "real_world_use_cases_and_benchmarks",
            "Value Proposition": "value_proposition",
            "Future Enhancements": "future_enhancements"
        }

        for line in lines:
            # Check if the line is a section header
            matched_header = None
            for header_title, key in section_key_map.items():
                # Use a regex to match bolded headers, allowing for optional leading/trailing spaces
                if re.match(rf"^\s*\*\*\s*{re.escape(header_title)}\s*\*\*\s*$", line):
                    matched_header = key
                    break
            
            if matched_header:
                if current_section_key:
                    parsed_content[current_section_key] = "\n".join(section_content_lines).strip()
                current_section_key = matched_header
                section_content_lines = []
            elif current_section_key:
                section_content_lines.append(line)
        
        # Add the last section's content
        if current_section_key:
            parsed_content[current_section_key] = "\n".join(section_content_lines).strip()

        # Fill in any missing sections with "Content not found."
        for key in section_key_map.values():
            if key not in parsed_content:
                parsed_content[key] = "Content not found."

        # Convert Markdown bolding to HTML bolding and Markdown lists to HTML lists for all content
        for key, value in parsed_content.items():
            # Convert bolding first
            value = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', value)
            # Convert H2 headers
            value = re.sub(r'^##\s*(.*)$', r'<h2>\1</h2>', value, flags=re.MULTILINE)
            # Then convert lists
            value = markdown_to_html_lists(value)
            # Remove any remaining stray asterisks (not part of bolding or lists)
            value = re.sub(r'(?<!<strong>)\*(?!</strong>)', '', value) # Remove * not part of bold
            value = re.sub(r'(?<!<li>)\*(?!</li>)', '', value) # Remove * not part of list
            parsed_content[key] = value

        # No chart generation for now, metrics_chart will be empty
        metrics_chart_base64 = ""

        # Render HTML template
        template = self.env.get_template('report_template.html')
        html_output = template.render(
            project_title=demo or "Enterprise Project Documentation",
            date="July 22, 2025", # Hardcoded for now
            executive_summary=parsed_content.get("executive_summary", ""),
            functional_architecture=parsed_content.get("functional_architecture", ""),
            ai_capabilities_used=parsed_content.get("ai_capabilities_used", ""),
            key_metrics_description=parsed_content.get("key_metrics_tracked", ""), # Use key_metrics_tracked for description
            metrics_chart=metrics_chart_base64,
            suggested_tech_stack=parsed_content.get("suggested_tech_stack", ""),
            real_world_applications=parsed_content.get("real_world_use_cases_and_benchmarks", ""),
            value_proposition=parsed_content.get("value_proposition", ""),
            future_enhancements=parsed_content.get("future_enhancements", "")
        )

        # Generate PDF
        output_pdf_path = os.path.join(os.getcwd(), "generated_documentation.pdf")
        generate_pdf(html_output, output_pdf_path)

        return f"Documentation generated successfully! You can find it at: {output_pdf_path}"

class AgentState(TypedDict):
    user_input: Optional[dict]
    research_findings: Optional[dict] # Changed to dict to hold general and real-world findings
    capability_enhancements: Optional[str]
    documentation: Optional[str]
