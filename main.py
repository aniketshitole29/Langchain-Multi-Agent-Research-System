from src.tools.tools import web_search, scrape_webpage

output = web_search.invoke("What is the latest news on AI research?")
output1 = scrape_webpage.invoke(output.split("URL: ")[1].split("\n")[0])  # Extract the URL from the search results and scrape it
print(output1)