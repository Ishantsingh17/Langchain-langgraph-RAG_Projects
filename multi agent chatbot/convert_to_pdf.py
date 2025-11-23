import markdown
import os
from weasyprint import HTML

# Get the absolute path of the directory where the script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

# Define file paths relative to the script's location
markdown_file = os.path.join(script_dir, 'Formatted_Documentation.md')
output_pdf = os.path.join(script_dir, 'Automated_Payroll_System_Documentation_V2.pdf')

try:
    with open(markdown_file, 'r', encoding='utf-8') as f:
        md_content = f.read()

    html_content = markdown.markdown(md_content)

    # Add some basic styling for better readability
    html_with_style = f"""
    <html>
    <head>
        <style>
            body {{ font-family: sans-serif; line-height: 1.6; font-size: 12pt; }}
            h1, h2, h3 {{ color: #2c3e50; }}
            h1 {{ font-size: 24pt; border-bottom: 2px solid #ccc; padding-bottom: 10px;}}
            h2 {{ font-size: 18pt; border-bottom: 1px solid #eee; padding-bottom: 5px; }}
            h3 {{ font-size: 14pt; }}
            ul {{ list-style-type: disc; padding-left: 20px; }}
            li {{ margin-bottom: 8px; }}
            code {{ background-color: #f4f4f4; padding: 2px 4px; border-radius: 4px; font-family: monospace; }}
        </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """

    HTML(string=html_with_style).write_pdf(output_pdf)
    print(f"Success! Your new PDF is ready: {output_pdf}")

except FileNotFoundError:
    print(f"Error: The file {markdown_file} was not found. Please ensure it exists in the same directory as the script.")
except Exception as e:
    print(f"An unexpected error occurred: {e}")