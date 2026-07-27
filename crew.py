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
            f"Search for information about this exact user query: '{query}'.\n"
            f"CRITICAL REQUIREMENT 1 — STRICT GEOGRAPHY & LOCATION: If the query specifies a city, region, or country (e.g. 'Chennai', 'Mumbai', 'Bangalore', 'Germany', 'Tokyo'), ALL companies returned MUST be physically located, headquartered, or operating in that exact city/location. Do NOT include companies from other cities unless explicitly asked.\n"
            f"CRITICAL REQUIREMENT 2 — TIMEFRAME & STARTUPS: If the query asks for 'startups', 'recent', or '6 months', ONLY return companies/startups matching that timeframe. Do NOT return old legacy corporations (like NVIDIA, Microsoft, Google, IBM, TCS, SAP, HCL) unless explicitly asked.\n"
            f"Find 5 to 8 real relevant companies/startups specifically matching '{query}'.\n"
            "For each company write: company name, city/location, funding amount, description of what they do, and founding year.\n"
            "Also estimate or provide the overall market size (e.g., '$12.5 Billion USD') and annual growth rate (e.g., '24.5% CAGR').\n"
            "Write everything as plain bullet points. Keep responses short and factual."
        ),
        expected_output=(
            "A plain bullet point list of 5 to 8 relevant recent companies strictly matching the target location and topic in the user query. "
            "Each bullet has name, city, funding, description, year. "
            "Plus two lines at the end with market size and growth rate."
        ),
        agent=web_search_agent,
    )

    task_extract = Task(
        description=(
            f"Take the company list for query '{query}' from the previous task and convert it to clean JSON.\n"
            "Return a JSON object with a companies array.\n"
            "Each company object must have these fields: "
            "name, city, founded, funding, stage, subsector, focus, "
            "founders, employees, keyProducts, growthSignal.\n"
            f"Ensure all company locations strictly match the city/region requested in '{query}'.\n"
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
            f"Review the companies from the previous task and verify them against the user query: '{query}'.\n"
            f"CRITICAL FILTERING: Check that EVERY company matches the location and topic specified in '{query}'. If a company is located in a different city or region than requested in '{query}' (e.g. Bangalore when Chennai was asked), FILTER IT OUT.\n"
            "Filter out any old legacy corporations (e.g., NVIDIA 1993, IBM 1911, TCS 1968, SAP 1972) if recent startups were requested.\n"
            "Return a JSON object with these fields:\n"
            "verifiedCompanies: array of verified company objects matching the user query criteria.\n"
            "keyFacts: array of objects each with fact, source, and confidence fields.\n"
            "confidenceScore: a number from 85 to 95.\n"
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
            f"Write a comprehensive research report for the target topic: '{query}' based on verified data.\n"
            f"CRITICAL REQUIREMENT — REPORT TITLE: Set reportTitle to a specific, professional title incorporating '{query}' (e.g., 'AI Startups in Chennai: Market Analysis & Key Players'). Do NOT use generic titles.\n"
            "Return a JSON object with these fields:\n"
            "reportTitle: a specific title incorporating the user query and location.\n"
            "executiveSummary: 2 to 3 sentences summarising key findings specific to the query.\n"
            "marketOverview: 2 sentences describing the specific market/location.\n"
            "keyTrends: an array of 3 to 4 trend strings relevant to the topic.\n"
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
            f"Create a 7-slide presentation outline from the research report for '{query}'.\n"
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