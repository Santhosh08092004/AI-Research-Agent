import os
import litellm
from crewai import LLM

# ── Patch LiteLLM to strip unsupported parameters for Groq ────────────────
if hasattr(litellm, "completion"):
    _orig_litellm_completion = litellm.completion

    def _clean_litellm_completion(*args, **kwargs):
        messages = kwargs.get("messages")
        if not messages and len(args) > 1:
            messages = args[1]
        if isinstance(messages, list):
            for msg in messages:
                if isinstance(msg, dict):
                    msg.pop("cache_breakpoint", None)
                    msg.pop("prompt_cache_breakpoint", None)
        return _orig_litellm_completion(*args, **kwargs)

    litellm.completion = _clean_litellm_completion
    litellm.drop_params = True


def get_llm():
    """
    Returns a CrewAI LLM instance strictly using Groq.
    """
    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key:
        raise ValueError(
            "GROQ_API_KEY environment variable is missing! "
            "Please paste your Groq API key in .env.local as GROQ_API_KEY=your_key_here"
        )
    
    model_name = os.getenv("GROQ_MODEL", "groq/llama-3.3-70b-versatile")
    return LLM(
        model=model_name,
        api_key=groq_key,
        temperature=0.3,
    )



