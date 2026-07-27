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
            f"Search for information about this exact topic: '{query}'.\n"
            f"CRITICAL REQUIREMENT 1: All companies MUST strictly belong to the topic and geographical region specified in '{query}'.\n"
            f"CRITICAL REQUIREMENT 2: TIMEFRAME MATCHING — If the query specifies a timeframe like 'last 6 months', 'recent', or 'startups', ONLY return companies/startups founded or launched recently in that timeframe (e.g. 2024, 2025, 2026).\n"
            "Do NOT return old legacy corporations (like NVIDIA, Microsoft, Google, IBM, TCS, SAP, HCL) founded decades ago (e.g. 1993, 1994, 1996, 2007) unless explicitly asked.\n"
            "Find 5 to 8 real recent companies/startups in this space.\n"
            "For each company write: company name, city/location, funding amount, description of what they do, and founding year.\n"
            "Also estimate or provide the overall market size (e.g., '$12.5 Billion USD') and annual growth rate (e.g., '24.5% CAGR').\n"
            "Write everything as plain bullet points. Keep responses short and factual."
        ),
        expected_output=(
            "A plain bullet point list of 5 to 8 relevant recent companies matching the exact query timeframe and region. "
            "Each bullet has name, city, funding, description, year. "
            "Plus two lines at the end with market size and growth rate."
        ),
        agent=web_search_agent,
    )

    task_extract = Task(
        description=(
            "Take the company list from the previous task and convert it to clean JSON.\n"
            "Return a JSON object with a companies array.\n"
            "Each company object must have these fields: "
            "name, city, founded, funding, stage, subsector, focus, "
            "founders, employees, keyProducts, growthSignal.\n"
            "Ensure company founding years match the requested timeframe (e.g., 2024/2025/2026 for recent startups).\n"
            "Also include marketSize (e.g., '$12.5B USD') and growthRate (e.g., '22.4% CAGR').\n"
            "Return raw JSON only. No explanation text before or after."
        ),
        expected_output=(
            "A valid JSON object with a companies array, marketSize, and growthRate fields. "
            "Raw JSON only, no markdown, no explanation."
        ),
        agent=data_extraction_agent,
        context=[task_search],
    )

    task_verify = Task(
        description=(
            "Review the companies from the previous task and verify the data against the user query criteria.\n"
            "Filter out any old legacy corporations (e.g., NVIDIA 1993, IBM 1911, TCS 1968, SAP 1972) if the user requested recent startups or 6-month data.\n"
            "Return a JSON object with these fields:\n"
            "verifiedCompanies: array of recent company objects with a verified true or false field added.\n"
            "keyFacts: array of objects each with fact, source, and confidence fields.\n"
            "confidenceScore: a number from 80 to 95.\n"
            "marketSize: a string like '$14.2 Billion USD'.\n"
            "growthRate: a string like '23.5% CAGR'.\n"
            "Return raw JSON only. No explanation text before or after."
        ),
        expected_output=(
            "A valid JSON object with verifiedCompanies, keyFacts, "
            "confidenceScore, marketSize, and growthRate fields. "
            "Raw JSON only, no markdown, no explanation."
        ),
        agent=fact_verification_agent,
        context=[task_extract],
    )

    task_report = Task(
        description=(
            "Write a research report based on the verified data from the previous task.\n"
            "Return a JSON object with these fields:\n"
            "reportTitle: a professional title string.\n"
            "executiveSummary: 2 to 3 sentences summarising key findings.\n"
            "marketOverview: 2 sentences describing the market.\n"
            "keyTrends: an array of 3 to 4 trend strings.\n"
            "opportunities: 1 to 2 sentences about opportunities.\n"
            "challenges: 1 to 2 sentences about challenges.\n"
            "outlook: 1 to 2 sentences about the future outlook.\n"
            "Return raw JSON only. No explanation text before or after."
        ),
        expected_output=(
            "A valid JSON object with reportTitle, executiveSummary, marketOverview, "
            "keyTrends, opportunities, challenges, and outlook fields. "
            "Raw JSON only, no markdown, no explanation."
        ),
        agent=report_writer_agent,
        context=[task_verify],
    )

    task_present = Task(
        description=(
            "Create a 7-slide presentation outline from the research report.\n"
            "Return a JSON object with totalSlides set to 7 and a slides array.\n"
            "Each slide object must have: slideNum, type, title, and bullets array.\n"
            "Slide 1 type is title and has a subtitle field instead of bullets.\n"
            "Slides 2 through 7 type is content and each has 3 to 4 bullet strings.\n"
            "Slide titles should be: Executive Summary, Market Overview, Key Players, "
            "Key Trends, Opportunities and Challenges, Outlook.\n"
            "Return raw JSON only. No explanation text before or after."
        ),
        expected_output=(
            "A valid JSON object with totalSlides equal to 7 and a slides array "
            "of 7 slide objects. Raw JSON only, no markdown, no explanation."
        ),
        agent=presentation_agent,
        context=[task_report],
    )

    crew = Crew(
        agents=[
            web_search_agent,
            data_extraction_agent,
            fact_verification_agent,
            report_writer_agent,
            presentation_agent,
        ],
        tasks=[
            task_search,
            task_extract,
            task_verify,
            task_report,
            task_present,
        ],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff()

    return {
        "raw_output": get_raw(result),
        "task_outputs": {
            "search":  get_raw(task_search.output),
            "extract": get_raw(task_extract.output),
            "verify":  get_raw(task_verify.output),
            "report":  get_raw(task_report.output),
            "present": get_raw(task_present.output),
        },
    }