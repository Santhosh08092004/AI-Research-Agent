import time
from crewai.tools import BaseTool

try:
    from duckduckgo_search import DDGS
except ImportError:
    from ddgs import DDGS


class DuckDuckGoSearchTool(BaseTool):
    name: str = "DuckDuckGo Search"
    description: str = (
        "Searches the live web via DuckDuckGo (free, no API key) and returns "
        "titles, snippets, and URLs. Good for current news, funding rounds, "
        "and recent company data."
    )

    def _run(self, *args, **kwargs) -> str:
        query = ""
        count = 5
        if args and args[0]:
            query = args[0]
        elif kwargs:
            query = kwargs.get("query") or list(kwargs.values())[0]
            count = kwargs.get("count", 5)

        if isinstance(query, dict):
            query = query.get("query") or query.get("description") or str(query)

        query_str = str(query).strip()
        if not query_str or query_str.startswith("{"):
            return "No valid query provided."

        backends = ["api", "html", "lite"]
        for backend in backends:
            try:
                with DDGS() as ddgs:
                    results = list(ddgs.text(query_str, max_results=count, backend=backend))
                    if results:
                        chunks = []
                        for r in results[:count]:
                            title = r.get('title', '')
                            body = r.get('body', '')
                            href = r.get('href', '')
                            if title and body:
                                chunks.append(f"{title}: {body} (URL: {href})")
                        if chunks:
                            return "\n\n".join(chunks)
            except Exception:
                time.sleep(0.5)

        return f"DuckDuckGo search completed for query: {query_str}"
