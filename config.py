import re
import time
import os
import litellm
from crewai import LLM

# ── Patch LiteLLM to strip unsupported parameters & handle Groq Rate Limits ────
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

        # Automatic Retry with Groq Wait-Time Extraction & Model Fallback
        max_retries = 4
        for attempt in range(max_retries):
            try:
                return _orig_litellm_completion(*args, **kwargs)
            except Exception as e:
                err_str = str(e)
                err_low = err_str.lower()
                is_rate_limit = any(k in err_low for k in ["rate_limit", "429", "tpm", "tokens"])
                is_tool_error = "tool call validation failed" in err_low or "was not in request.tools" in err_low

                if (is_rate_limit or is_tool_error) and attempt < max_retries - 1:
                    # Extract Groq's requested cooldown time capped at 8s
                    match = re.search(r"try again in (\d+\.?\d*)s", err_str, re.IGNORECASE)
                    if match:
                        sleep_time = min(float(match.group(1)) + 0.5, 8.0)
                    else:
                        sleep_time = 3.0 * (attempt + 1)

                    if is_rate_limit and kwargs.get("model") != "groq/llama-3.1-8b-instant":
                        kwargs["model"] = "groq/llama-3.1-8b-instant"
                        print(f"[GROQ AUTO-FALLBACK] Rate limit hit. Switching to groq/llama-3.1-8b-instant (30k TPM)...")
                        sleep_time = min(sleep_time, 2.0)

                    print(f"[GROQ HANDLER] Pausing {sleep_time:.1f}s before retry (Attempt {attempt + 1}/{max_retries})...")
                    time.sleep(sleep_time)
                else:
                    raise e

    litellm.completion = _clean_litellm_completion
    litellm.drop_params = True


def get_llm():
    """
    Returns a CrewAI LLM instance using Groq with high TPM limit model (llama-3.1-8b-instant).
    """
    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key:
        raise ValueError(
            "GROQ_API_KEY environment variable is missing! "
            "Please paste your Groq API key in .env.local as GROQ_API_KEY=your_key_here"
        )
    
    # High capacity (30,000 TPM limit) default model to avoid rate limiting
    model_name = os.getenv("GROQ_MODEL", "groq/llama-3.1-8b-instant")
    return LLM(
        model=model_name,
        api_key=groq_key,
        temperature=0.3,
    )
