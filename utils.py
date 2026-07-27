import json
import re


def safe_json(text: str, fallback: dict) -> dict:
    """
    Multi-strategy JSON extractor that handles messy LLM output.
    Tries several strategies before returning fallback. Never raises.
    """
    if not text or not isinstance(text, str):
        return fallback

    # Strategy 1: strip markdown fences and parse directly
    clean = re.sub(r"```(?:json)?|```", "", text).strip()
    try:
        result = json.loads(clean)
        if isinstance(result, dict):
            return result
        if isinstance(result, list):
            return {"companies": result}
    except Exception:
        pass

    # Strategy 2: find the LARGEST valid {...} block
    best_obj, best_len = None, 0
    for start in [m.start() for m in re.finditer(r"\{", clean)]:
        depth = 0
        for i, ch in enumerate(clean[start:], start):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    candidate = clean[start: i + 1]
                    try:
                        parsed = json.loads(candidate)
                        if isinstance(parsed, dict) and len(candidate) > best_len:
                            best_obj, best_len = parsed, len(candidate)
                    except Exception:
                        pass
                    break
    if best_obj:
        return best_obj

    # Strategy 3: find a [...] array and wrap it
    for start in [m.start() for m in re.finditer(r"\[", clean)]:
        depth = 0
        for i, ch in enumerate(clean[start:], start):
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    candidate = clean[start: i + 1]
                    try:
                        parsed = json.loads(candidate)
                        if isinstance(parsed, list) and parsed:
                            return {"companies": parsed}
                    except Exception:
                        pass
                    break

    # Strategy 4: fix common LLM formatting quirks then retry
    fixed = clean
    fixed = re.sub(r",\s*([}\]])", r"\1", fixed)             # trailing commas
    fixed = re.sub(r"([{,]\s*)(\w+)\s*:", r'\1"\2":', fixed)  # unquoted keys
    try:
        result = json.loads(fixed)
        if isinstance(result, dict):
            return result
    except Exception:
        pass

    # Strategy 5: key:value line reconstruction
    kv: dict = {}
    for line in clean.splitlines():
        m = re.match(r'^\s*["\']?(\w+)["\']?\s*[=:]\s*["\']?(.*?)["\']?\s*,?\s*$', line)
        if m:
            kv[m.group(1).strip()] = m.group(2).strip()
    if len(kv) >= 2:
        return kv

    return fallback
