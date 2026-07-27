from crewai import LLM

def get_llm():
    """
    Returns a CrewAI LLM instance using Ollama (local, free).
    Make sure Ollama is running: `ollama serve`
    And model is pulled: `ollama pull llama3`
    """
    return LLM(
        model="ollama/llama3.2:1b",
        base_url="http://localhost:11434",
        temperature=0.3,
    )
