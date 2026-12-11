"""
preflight.py - check an API request for common production prompt problems BEFORE sending it.

Run:  python code/preflight.py
Use in your app: call preflight(request, model) and log or block on warnings.
"""
import re  # regular expressions find patterns like dates in text

REASONING_SMELLS = [r"think step[- ]by[- ]step", r"explain your reasoning", r"think (harder|more|longer)"]


def preflight(request: dict, model: str, reasoning: bool = True) -> list[str]:
    """Return a list of human-readable warnings for one request dict."""
    warnings = []
    messages = request.get("messages", [])
    system = str(request.get("system", ""))
    if messages and messages[-1].get("role") == "assistant" and "claude" in model:
        warnings.append("Prefill: last message is 'assistant' - newer Claude models return HTTP 400.")
    if request.get("thinking") and request.get("max_tokens", 0) < 1000:
        warnings.append("max_tokens is small while thinking is on - the answer may be cut off.")
    if re.search(r"\d{4}-\d{2}-\d{2}|today is|current time", system[:200], re.I):
        warnings.append("Date/time near the start of the system prompt - this breaks prompt caching.")
    text = (system + " " + " ".join(str(m.get("content", "")) for m in messages)).lower()
    if reasoning and any(re.search(p, text) for p in REASONING_SMELLS):
        warnings.append("Reasoning model + 'think step by step' style instruction - remove it, use effort.")
    for tool in request.get("tools", []):
        if len(tool.get("description", "").split()) < 15:
            warnings.append(f"Tool '{tool.get('name')}' has a very short description (<15 words).")
    return warnings


if __name__ == "__main__":
    bad = {"system": "Today is 2026-12-12. You are a helpful bot. Think step by step.",
           "thinking": {"type": "adaptive"}, "max_tokens": 300,
           "tools": [{"name": "get_weather", "description": "Gets weather."}],
           "messages": [{"role": "user", "content": "Weather?"}, {"role": "assistant", "content": "{"}]}
    for w in preflight(bad, "claude-sonnet-5-5"):
        print("⚠️ ", w)
