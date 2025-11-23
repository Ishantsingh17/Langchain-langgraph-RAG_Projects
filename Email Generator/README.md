# Email/Report Generator (Prompt Engineering Showcase)

This web application helps users generate weekly status reports or client emails using structured inputs such as Jira tickets, time logs, highlights, blockers, and next steps. The app integrates with Google's Gemini API (`gemma-2-27b-it`) and generates professional email/report content using prompt engineering.

## Setup Instructions

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/email-generator.git
    cd email-generator
    ```

2.  **Create a virtual environment and activate it:**

    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install the dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Create a `.env` file** by copying the example file:

    ```bash
    cp .env.example .env
    ```

5.  **Add your Google Gemini API key** to the `.env` file:

    ```
    GOOGLE_API_KEY="your_actual_api_key"
    ```

6.  **Build the Knowledge Base (RAG)**:
    - Create a `knowledge_base` directory in the project root.
    - Place your `.txt`, `.md`, or `.pdf` documents (past reports, project docs, etc.) into this directory.
    - Run the embedding script to process these documents and create the vector store:
      ```bash
      python embed_documents.py
      ```
    - Alternatively, you can upload files directly via the web UI and then click 'Embed Documents'.

7.  **Run the Flask application:**

    ```bash
    flask run
    ```

    The application will be available at `http://127.0.0.1:5000`.

## How the App Works

The application uses a Flask backend to serve an HTML form. When the user fills out the form and clicks "Generate", the backend performs the following:

1.  **Retrieval-Augmented Generation (RAG)**: It queries the vector store (built from your knowledge base) using keywords from the form inputs to retrieve relevant contextual information.
2.  **Prompt Construction**: It constructs a detailed prompt, injecting the retrieved context along with the user's structured inputs.
3.  **Gemini API Call**: The prompt is sent to the Google Gemini API, which generates a professional email or report.
4.  **Display Output**: The generated text is then displayed to the user.

## How to Add More Tones or Input Fields

-   **To add more tones:**
    1.  Open the `templates/index.html` file.
    2.  Add a new `<option>` to the "Tone" dropdown menu.
    3.  The backend will automatically handle the new tone and include it in the prompt sent to the Gemini API.

-   **To add more input fields:**
    1.  Open the `templates/index.html` file and add a new form field (e.g., a `<textarea>` or `<input>`).
    2.  In `app.py`, update the `generate` function to retrieve the data from the new field using `request.form.get('new_field_name')`.
    3.  Modify the `prompt_template` in `app.py` to include the new field.