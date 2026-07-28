from crewai import Task, Crew, Process
from agents import make_agents


def get_raw(task_output) -> str:
    if task_output is None:
        return ""
    if hasattr(task_output, "raw") and task_output.raw:
        return task_output.raw
    for attr in ("output", "result", "text"):
        val = getattr(task_output, attr, None)
        if val:
            return str(val)
    return str(task_output) or ""


def run_research_crew(query: str) -> dict:

    (
        web_search_agent,
        data_extraction_agent,
        fact_verification_agent,
        report_writer_agent,
        presentation_agent,
    ) = make_agents()

    task_search = Task(
        description=(
            f"Search for accurate, up-to-date information directly answering this user query: '{query}'.\n"
            f"If the query asks about a specific company or office (e.g. 'Accenture location in Chennai'), find its exact office locations, addresses, branches, landmarks, and key details.\n"
            f"If the query asks a general question or topic, find precise, factual explanations and information.\n"
            f"Be precise, factual, and strictly relevant to what the user wants to know."
        ),
        expected_output=(
            "Factual, detailed research notes and web search findings answering the prompt."
        ),
        agent=web_search_agent,
    )

    task_report = Task(
        description=(
            f"Synthesize the search findings into a comprehensive, beautifully structured ChatGPT/Gemini-style response directly answering the user query: '{query}'.\n"
            "Format the entire response in rich Markdown:\n"
            "- Start with a clean `# Title` matching the topic (do NOT append any artificial suffixes like ': Market Analysis' or ': Overview').\n"
            "- Provide a clear, direct answer overview.\n"
            "- Create custom, prompt-specific sections (using `##` headers, bullet points, bold text, lists, or tables as appropriate for what the user asked).\n"
            "- Do NOT force generic static topics like 'Market Overview', 'Executive Summary', 'Opportunities & Challenges', or 'Outlook' unless specifically relevant.\n"
            "Deliver a helpful, complete, well-formatted response."
        ),
        expected_output=(
            "A well-structured, clear Markdown document answering the user query directly in ChatGPT / Gemini response format."
        ),
        agent=report_writer_agent,
        context=[task_search],
    )

    crew = Crew(
        agents=[
            web_search_agent,
            report_writer_agent,
        ],
        tasks=[
            task_search,
            task_report,
        ],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff()

    return {
        "raw_output": get_raw(result),
        "task_outputs": {
            "search": get_raw(task_search.output),
            "report": get_raw(task_report.output),
        },
    }
