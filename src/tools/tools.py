from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from tavily import TavilyClient
from rich import print
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information on a topic. Retuerns Title, URL, and Snippet. Use this tool when you need to find information on a topic that is not already known or when you need to find recent information.
    """
    results = tavily.search(query=query,max_results=5)
    
    out = []
    
    for result in results["results"]:
        out.append(
            f"Title: {result['title']}\nURL: {result['url']}\nSnippet: {result['content'][:300]}\n"
        )

    return ("\n---------------------------------------------------\n".join(out))

@tool
def scrape_webpage(url: str) -> str:
    """
    Scrape a webpage for information. Returns the text content of the page. Use this tool when you need to find information on a topic that is not already known or when you need to find recent information.
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) " 
            "AppleWebKit/537.36 (KHTML, like Gecko) " 
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Referrer": "https://www.google.com/",
    }
    
    try:
        #---Fetch the webpage content using requests with headers
        response = requests.get(
            url, 
            headers=headers, 
            timeout=15
        )
        
        response.raise_for_status()
        
        html = response.text

        # Strategy 1: Trafilatura (best for articales/blogs)
        
        extracted = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=False
        )
        
        if extracted and len(extracted.strip()) > 200:
            cleaned = re.sub(r'\s+', ' ', extracted)
            return cleaned[:5000]
        
        # Strategy 2: Readable (best for general webpages)
        
        doc = Document(html)
        clean_html = doc.summary()
        soup = BeautifulSoup(clean_html, 'html.parser')
        
        for tag in soup(["script", "style", "header", "footer", "nav", "aside", "form"]):
            tag.decompose()
        
        text = soup.get_text(separator=' ', strip=True)
        
        if text and len(text.strip()) > 200:
            cleaned = re.sub(r'\s+', ' ', text)
            return cleaned[:5000]
        
        # Strategy 3: Fallback to BeautifulSoup (basic extraction)
        
        for tag in soup(["script", "style", "header", "footer", "nav", "aside", "form"]):
            tag.decompose()
            
        text = soup.get_text(separator=' ', strip=True)
        
        cleaned = re.sub(r'\s+', ' ', text)
        
        if cleaned:
            return cleaned[:5000]
        
        return "could not extract meaningful content from the page."
    
    except requests.exceptions.Timeout:
        return "Request timed out while trying to fetch the webpage."
    
    except requests.exceptions.HTTPError as http_err:
        return f"HTTP error occurred: {http_err}"
    
    except Exception as e:
        return f"An error occurred while scraping the webpage: {e}"