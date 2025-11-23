
import os
import requests
from bs4 import BeautifulSoup
from flask import Flask, render_template, request
from google import genai
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Configure the generative AI model

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))


def get_article_text(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
        }
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            print(f"Failed to fetch URL: {url}, status code: {response.status_code}")
            return None
        soup = BeautifulSoup(response.content, 'html.parser')
        # Try <article> first
        article = soup.find('article')
        if article:
            text = article.get_text(separator='\n', strip=True)
            if text:
                print(f"Fetched article text (first 500 chars): {text[:500]}")
                return text
        # Fallback: all <p> tags
        paragraphs = soup.find_all('p')
        text = '\n'.join([p.get_text() for p in paragraphs])
        if text.strip():
            print(f"Fetched article text (first 500 chars): {text[:500]}")
            return text.strip()
        # Fallback: all <div> tags
        divs = soup.find_all('div')
        text = '\n'.join([div.get_text() for div in divs])
        if text.strip():
            print(f"Fetched article text (first 500 chars): {text[:500]}")
            return text.strip()
        print("No article text found in <article>, <p>, or <div> tags.")
        return None
    except Exception as e:
        print(f"Error fetching article: {e}")
        return None

@app.route('/', methods=['GET', 'POST'])
def index():
    summary = None
    article_text = None
    answer = None  # Ensure answer is always defined
    error = None
    if request.method == 'POST':
        url = request.form['url']
        article_text = get_article_text(url)
        if article_text:
            prompt = f"Summarize this news article for a five-year-old, including relevant emojis:\n\n{article_text}"
            try:
                response = client.models.generate_content(model="gemini-1.5-flash", contents=prompt)
                summary = response.text
                print(f"Model summary: {summary}")
            except Exception as e:
                print(f"Error from model: {e}")
                error = "There was an error generating the summary."
        else:
            error = "Could not fetch article text from the provided URL. Please check the URL and try again."
    return render_template('index.html', summary=summary, article_text=article_text, answer=answer, error=error)

@app.route('/ask', methods=['POST'])
def ask():
    question = request.form['question']
    article_text = request.form['article_text']
    prompt = f"Based on the following article, answer the question: {question}\n\nArticle:\n{article_text}"
    response = client.models.generate_content(model="gemini-1.5-flash", contents=prompt)
    answer = response.text
    # We need to re-render the index page with all the context
    # This is not ideal, a better approach would be to use a database or session to store the article context
    # For this example, we will just re-summarize the article to display it again
    summary_prompt = f"Summarize this news article for a five-year-old, including relevant emojis:\n\n{article_text}"
    summary_response = client.models.generate_content(model="gemini-1.5-flash", contents=summary_prompt)
    summary = summary_response.text
    return render_template('index.html', summary=summary, article_text=article_text, answer=answer)

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)
