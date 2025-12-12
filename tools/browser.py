"""
Browser Tools
Open URLs and search the web.
"""

import webbrowser
import urllib.parse


def open_url(url: str, new_window: bool = False) -> dict:
    """Open a URL in the default web browser.

    Args:
        url: URL to open (will add https:// if no protocol specified)
        new_window: If True, open in new window instead of new tab

    Returns:
        dict: Result of the operation
    """
    try:
        # Add https:// if no protocol specified
        if not url.startswith(("http://", "https://", "file://")):
            url = "https://" + url

        if new_window:
            webbrowser.open_new(url)
        else:
            webbrowser.open_new_tab(url)

        return {"result": f"Opened: {url}"}

    except Exception as e:
        return {"result": f"Error opening URL: {str(e)}"}


def google_search(query: str) -> dict:
    """Search Google for a query.

    Args:
        query: Search query

    Returns:
        dict: Result of the operation
    """
    try:
        encoded_query = urllib.parse.quote_plus(query)
        url = f"https://www.google.com/search?q={encoded_query}"
        webbrowser.open_new_tab(url)
        return {"result": f"Searching Google for: {query}"}

    except Exception as e:
        return {"result": f"Error searching Google: {str(e)}"}


def youtube_search(query: str) -> dict:
    """Search YouTube for a query.

    Args:
        query: Search query

    Returns:
        dict: Result of the operation
    """
    try:
        encoded_query = urllib.parse.quote_plus(query)
        url = f"https://www.youtube.com/results?search_query={encoded_query}"
        webbrowser.open_new_tab(url)
        return {"result": f"Searching YouTube for: {query}"}

    except Exception as e:
        return {"result": f"Error searching YouTube: {str(e)}"}


def open_github(repo: str = None) -> dict:
    """Open GitHub, optionally to a specific repository.

    Args:
        repo: Repository in format 'owner/repo' (optional)

    Returns:
        dict: Result of the operation
    """
    try:
        if repo:
            url = f"https://github.com/{repo}"
        else:
            url = "https://github.com"
        
        webbrowser.open_new_tab(url)
        return {"result": f"Opened: {url}"}

    except Exception as e:
        return {"result": f"Error opening GitHub: {str(e)}"}


def open_chatgpt() -> dict:
    """Open ChatGPT in the browser.

    Returns:
        dict: Result of the operation
    """
    try:
        webbrowser.open_new_tab("https://chat.openai.com")
        return {"result": "Opened ChatGPT"}

    except Exception as e:
        return {"result": f"Error opening ChatGPT: {str(e)}"}


def wikipedia_search(query: str) -> dict:
    """Search Wikipedia for a query.

    Args:
        query: Search query

    Returns:
        dict: Result of the operation
    """
    try:
        encoded_query = urllib.parse.quote_plus(query)
        url = f"https://en.wikipedia.org/wiki/Special:Search?search={encoded_query}"
        webbrowser.open_new_tab(url)
        return {"result": f"Searching Wikipedia for: {query}"}

    except Exception as e:
        return {"result": f"Error searching Wikipedia: {str(e)}"}


# Tool declarations for Gemini
BROWSER_TOOL_DECLARATIONS = [
    {
        "name": "open_url",
        "description": "Open a URL in the default web browser.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "url": {
                    "type": "STRING",
                    "description": "URL to open (e.g., 'google.com', 'https://github.com')",
                },
                "new_window": {
                    "type": "BOOLEAN",
                    "description": "If true, open in a new browser window instead of a new tab",
                },
            },
            "required": ["url"],
        },
    },
    {
        "name": "google_search",
        "description": "Open Google and search for a query.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {
                    "type": "STRING",
                    "description": "Search query",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "youtube_search",
        "description": "Open YouTube and search for a query (videos, music, tutorials, etc.).",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {
                    "type": "STRING",
                    "description": "Search query",
                },
            },
            "required": ["query"],
        },
    },
]
