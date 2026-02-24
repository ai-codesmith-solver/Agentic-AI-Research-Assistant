"""
This module defines a FastMCP server with various tools for web search, Wikipedia search, stock information retrieval, news fetching, and research paper searching using OpenAlex API. 
The tools are designed to be used in an agentic AI research assistant context.
Tools:
1. web_search_tool: Fetches search results from the web using TavilySearch.
2. wikipedia_search_tool: Fetches Wikipedia information using LangChain wrapper.
3. stock_info_tool: Retrieves the latest stock price for a given symbol.
4. search_news: Fetches the latest news articles from Google News RSS.
5. search_openalex: Fetches research papers from OpenAlex API.
"""


from fastmcp import FastMCP
from fastmcp import FastMCP
from langchain_tavily import TavilySearch
import os
from dotenv import load_dotenv
from langchain_community.tools import WikipediaQueryRun
from langchain_classic.utilities import WikipediaAPIWrapper
import requests
import feedparser
from urllib.parse import quote


load_dotenv()

# Helper function to decode OpenAlex abstract from inverted index format
def decode_abstract(index):
    if not index:
        return "No abstract available"

    words = sorted(
        [(pos, word) for word, positions in index.items() for pos in positions]
    )

    return " ".join(word for pos, word in words)



mcp=FastMCP("mcp-server")


@mcp.tool()
def web_search_tool(query: str, result: int = 4):
    """
    Fetch search results from the web using TavilySearch.
    Args:
        query (str): The search query.
        result (int): Maximum number of results to fetch. Default is 4.
    Returns:
        dict: Search results.
    """
    tools=TavilySearch(max_results=result)
    result=tools.invoke(query)
    return result
    

@mcp.tool()
def wikipedia_search_tool(query: str):
    """
    Fetch Wikipedia information using LangChain wrapper.
    Args:
        query (str): The search query.
    Returns:
        dict: Title, summary, URL, and sections of the Wikipedia page.
    """

    wikipedia=WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())
    result=wikipedia.run(query)

    return result


@mcp.tool()
def stock_info_tool(symbol: str):
    """
    Retrieve the latest stock price for a given symbol (e.g., AAPL, TSLA).
    Args:
        symbol (str): Stock symbol to fetch the price for.
    Returns:
        dict: Latest stock price information.
    """

    api_key=os.getenv("ALPHA_VANTAGE_KEY")
    url=f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={api_key}"
    result=requests.get(url)

    return result.json()

@mcp.tool()
def search_news(query, limit=4):
    """
    Fetch the latest news articles from Google News RSS.
    Args:
        query (str): The search query.
        limit (int): Maximum number of news articles to fetch. Default is 4.
    Returns:
        list: Latest news articles with title, source, published date, and link.
    """

    # encode query for URL
    encoded_query = quote(query)

    url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-IN&gl=IN&ceid=IN:en"

    feed = feedparser.parse(url)

    news_list = []

    for entry in feed.entries[:limit]:
        news_list.append({
            "title": entry.title,
            "source": entry.source.title if "source" in entry else "Unknown",
            "published": entry.published,
            "link": entry.link
        })

    return news_list


@mcp.tool()
def search_openalex(query, limit=2):
    """
    Fetch research papers from OpenAlex API.
    Args:
        query (str): The search query.
        limit (int): Maximum number of papers to fetch. Default is 2.
    Returns:
        list: List of research papers with title, authors, year, citations, topic, abstract, PDF URL, and link.
    """
    url = "https://api.openalex.org/works"

    params = {
        "search": query,
        "per-page": limit,
        "sort": "publication_date:desc"
    }

    response = requests.get(url, params=params)
    data = response.json()

    papers = []

    for work in data["results"]:

        authors = [
            a["author"]["display_name"]
            for a in work.get("authorships", [])[:3]
        ]

        # ✅ SAFE topic extraction
        topic = None
        if work.get("primary_topic"):
            topic = work["primary_topic"].get("display_name")

        # extract PDF
        pdf_url = None

        if work.get("best_oa_location"):
            pdf_url = work["best_oa_location"].get("pdf_url")

        if not pdf_url and work.get("content_urls"):
            pdf_url = work["content_urls"].get("pdf")

        abstract = decode_abstract(work.get("abstract_inverted_index"))

        papers.append({
            "title": work.get("title"),
            "authors": authors,
            "year": work.get("publication_year"),
            "citations": work.get("cited_by_count"),
            "topic": topic if topic else "Not specified",
            "abstract": abstract,
            "pdf": pdf_url,
            "link": work.get("primary_location", {}).get("landing_page_url"),
        })

    return papers


if __name__=="__main__":
    mcp.run(transport="streamable-http",port=8000)