

import os
import datetime
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from dotenv import load_dotenv
import google.generativeai as genai
from werkzeug.utils import secure_filename

# Import RAG components
from retriever import get_retriever
from embed_documents import embed_documents

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Configure the Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Configure upload folder
UPLOAD_FOLDER = 'knowledge_base'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'md'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/embed", methods=["POST"])
def embed():
    """Endpoint to trigger the embedding process."""
    try:
        embed_documents()
        return jsonify({"message": "Successfully embedded documents from the knowledge base."}), 200
    except Exception as e:
        return jsonify({"error": f"An error occurred during embedding: {e}"}), 500

@app.route("/upload", methods=["POST"])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        return jsonify({"message": "File successfully uploaded"}), 200
    else:
        return jsonify({"error": "Invalid file type"}), 400

@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json()

        project_name = data.get("project_name", "Project")
        jira_tickets = data.get("jira_tickets", "")
        time_logs = data.get("time_logs", "")
        highlights = data.get("highlights", "")
        blockers = data.get("blockers", "")
        next_steps = data.get("next_steps", "")
        recipient_type = data.get("recipient_type", "internal")
        tone = data.get("tone", "formal")
        current_date = datetime.date.today().strftime("%B %d, %Y")

        # Create a query for the retriever
        query = f"{project_name} {jira_tickets} {highlights} {blockers} {next_steps}"

        # Get the retriever and retrieve relevant documents
        retriever = get_retriever()
        retrieved_context = ""
        if retriever:
            relevant_docs = retriever.get_relevant_documents(query)
            retrieved_context = "\n\n".join([doc.page_content for doc in relevant_docs])

        prompt_template = """
You are a highly professional AI assistant that specializes in generating polished and business-ready emails or reports.

Your task is to take structured project updates and convert them into a clear, concise, and professionally formatted email or weekly status report. The communication should reflect the selected tone, be well-organized, and suitable for the recipient type provided.

Retrieved Context:
{retrieved_context}

Now use this context along with the structured inputs to generate the email/report:

Start the email with a clear subject line, like: "Weekly Status Report: {project_name} - {date}".

Below is the structured input related to a project's weekly progress:

==============================
Project Name:
{project_name}

Date:
{date}

Jira Tickets:
{jira_tickets}

Time Logs:
{time_logs}

Highlights:
{highlights}

Blockers:
{blockers}

Next Steps:
{next_steps}

Recipient Type:
{recipient_type}

Desired Tone:
{tone}
==============================

Instructions:
1. Start with a proper greeting (e.g., “Hi Team”, “Dear Client” based on recipient).
2. Format all section headers to be capitalized text only (e.g., JIRA TICKETS, TIME LOGS). Do not use any special characters like asterisks or any Markdown formatting.
3. Under each header, use bullet points to explain each sub-point clearly and step-by-step.
4. Adjust language to match the selected tone:
   - **Formal**: Professional and reserved
   - **Friendly**: Conversational but polite
   - **Assertive**: Direct and confident
5. Use proper grammar, spelling, and sentence structure.
6. Conclude with a polite closing and next-step reminder.

Ensure the response is complete, free from placeholders, and directly usable in email form.

Now generate the full email or report using the information above.
"""

        prompt = prompt_template.format(
            retrieved_context=retrieved_context,
            project_name=project_name,
            date=current_date,
            jira_tickets=jira_tickets,
            time_logs=time_logs,
            highlights=highlights,
            blockers=blockers,
            next_steps=next_steps,
            recipient_type=recipient_type,
            tone=tone,
        )

        model = genai.GenerativeModel("gemma-3-27b-it")
        response = model.generate_content(prompt)

        return jsonify({"generated_text": response.text})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/generate_from_docs", methods=["POST"])
def generate_from_docs():
    try:
        # 1. Read all documents from the knowledge_base
        doc_contents = []
        for filename in os.listdir(app.config['UPLOAD_FOLDER']):
            if allowed_file(filename):
                with open(os.path.join(app.config['UPLOAD_FOLDER'], filename), 'r', encoding='utf-8') as f:
                    doc_contents.append(f.read())
        
        if not doc_contents:
            return jsonify({"error": "No documents found in the knowledge base."}), 400

        combined_docs = "\n\n---\n\n".join(doc_contents)

        # 2. Create a prompt to categorize the information
        categorization_prompt = f"""
        You are an expert at analyzing project documents and extracting structured information.
        Read the following documents and categorize the content into these sections:
        - Jira Tickets
        - Time Logs
        - Weekly Highlights
        - Blockers
        - Next Steps

        If a section is not mentioned in the documents, leave it blank.

        Documents:
        {combined_docs}
        """

        # 3. Use the AI model to categorize the information
        model = genai.GenerativeModel("gemma-3-27b-it")
        categorization_response = model.generate_content(categorization_prompt)
        categorized_text = categorization_response.text

        # 4. Now, use the categorized text to generate the email
        data = request.get_json()
        project_name = data.get("project_name", "Project")
        recipient_type = data.get("recipient_type", "internal")
        tone = data.get("tone", "formal")
        current_date = datetime.date.today().strftime("%B %d, %Y")

        # Extract categorized info (this is a simple approach, might need refinement)
        def extract_section(text, section):
            try:
                return text.split(f"{section}:\n")[1].split('\n\n')[0].strip()
            except IndexError:
                return ""

        jira_tickets = extract_section(categorized_text, "Jira Tickets")
        time_logs = extract_section(categorized_text, "Time Logs")
        highlights = extract_section(categorized_text, "Weekly Highlights")
        blockers = extract_section(categorized_text, "Blockers")
        next_steps = extract_section(categorized_text, "Next Steps")

        # Get retriever and context (optional, but good to have)
        retriever = get_retriever()
        retrieved_context = ""
        if retriever:
            query = f"{project_name} {categorized_text}"
            relevant_docs = retriever.get_relevant_documents(query)
            retrieved_context = "\n\n".join([doc.page_content for doc in relevant_docs])

        # 5. Use the original email generation prompt
        prompt_template = """
        You are a highly professional AI assistant that specializes in generating polished and business-ready emails or reports.

        Your task is to take structured project updates and convert them into a clear, concise, and professionally formatted email or weekly status report. The communication should reflect the selected tone, be well-organized, and suitable for the recipient type provided.

        Retrieved Context:
        {retrieved_context}

        Now use this context along with the structured inputs to generate the email/report:

        Start the email with a clear subject line, like: "Weekly Status Report: {project_name} - {date}".

        Below is the structured input related to a project's weekly progress:

        ==============================
        Project Name:
        {project_name}

        Date:
        {date}

        Jira Tickets:
        {jira_tickets}

        Time Logs:
        {time_logs}

        Highlights:
        {highlights}

        Blockers:
        {blockers}

        Next Steps:
        {next_steps}

        Recipient Type:
        {recipient_type}

        Desired Tone:
        {tone}
        ==============================

        Instructions:
        1. Start with a proper greeting (e.g., “Hi Team”, “Dear Client” based on recipient).
        2. Format all section headers to be capitalized text only (e.g., JIRA TICKETS, TIME LOGS). Do not use any special characters like asterisks or any Markdown formatting.
        3. Under each header, use bullet points to explain each sub-point clearly and step-by-step.
        4. Adjust language to match the selected tone:
           - **Formal**: Professional and reserved
           - **Friendly**: Conversational but polite
           - **Assertive**: Direct and confident
        5. Use proper grammar, spelling, and sentence structure.
        6. Conclude with a polite closing and next-step reminder.

        Ensure the response is complete, free from placeholders, and directly usable in email form.

        Now generate the full email or report using the information above.
        """
        
        prompt = prompt_template.format(
            retrieved_context=retrieved_context,
            project_name=project_name,
            date=current_date,
            jira_tickets=jira_tickets,
            time_logs=time_logs,
            highlights=highlights,
            blockers=blockers,
            next_steps=next_steps,
            recipient_type=recipient_type,
            tone=tone,
        )

        final_response = model.generate_content(prompt)
        return jsonify({"generated_text": final_response.text})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
