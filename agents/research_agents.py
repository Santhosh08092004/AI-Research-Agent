"""
NOTE: I don't have your original agents/research_agents.py — this is a
reconstruction that matches how crew.py calls make_agents() (5 agents,
in this order). If your real file differs, just copy the `tools=[...]`
line from web_search_agent below into your existing file — that's the
only change that matters for Wikipedia + Brave search.
"""

from crewai import Agent
from config import get_llm
from tools import WikipediaSearchTool, DuckDuckGoSearchTool


def make_agents():
    llm = get_llm()

    web_search_agent = Agent(
        role="Web Research Specialist",
        goal="Find accurate, up-to-date information directly answering user queries using duckduckgo_search and wikipedia_search tools.",
        backstory="A meticulous research assistant who uses live web search to find exact facts and locations before answering questions.",
        tools=[DuckDuckGoSearchTool(), WikipediaSearchTool()],
        llm=llm,
        verbose=True,
    )

    data_extraction_agent = Agent(
        role="Data Extraction Specialist",
        goal="Convert unstructured research notes into clean, structured JSON.",
        backstory="An expert at parsing messy text into well-formed data.",
        llm=llm,
        verbose=True,
    )

    fact_verification_agent = Agent(
        role="Fact Verification Analyst",
        goal="Cross-check extracted data for accuracy and assign confidence scores.",
        backstory="A skeptical analyst who flags unverifiable or inconsistent claims.",
        llm=llm,
        verbose=True,
    )

    report_writer_agent = Agent(
        role="Research Report Writer",
        goal="Synthesize verified data into a clear, professional research report.",
        backstory="A sharp business writer who distills raw data into insight.",
        llm=llm,
        verbose=True,
    )

    presentation_agent = Agent(
        role="Presentation Designer",
        goal="Structure the report into a clean slide-by-slide outline.",
        backstory="A presentation specialist who knows how to structure information for slides.",
        llm=llm,
        verbose=True,
    )

    return (
        web_search_agent,
        data_extraction_agent,
        fact_verification_agent,
        report_writer_agent,
        presentation_agent,
    )
