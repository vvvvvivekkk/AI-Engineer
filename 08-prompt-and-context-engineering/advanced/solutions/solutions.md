# Module 08 Advanced — Solutions

Code assumes you ran notebook 05 sections 0–5 first (so `lint_for_reasoning`, `simulate`, `route`, `accuracy`, `TESTS`, `Ticket` exist).

## 1. Lint three prompts
```python
SMELLS[r"you must reason in (\d+) steps"] = "Fixed step counts constrain the model; state the goal instead."
for p in ["Think step by step and show your work.",
          "Decide if the refund policy allows this return.",
          "Goal: approve or reject this refund under policy v3. Cite the section. Output JSON {decision, section, reason}."]:
    print(lint_for_reasoning(p) or "OK")
```
Bad prompts trigger warnings; the great prompt states goal, constraint and output format and passes.

## 2. Cache killers
Killers: `{date}` and `{user_name}` in the first line, tools shuffled per call, policies after dynamic text.
Fixed order:
```
Tools: {tools in a FIXED order}
You are ShopBot. [2,000 tokens of policies]
---- dynamic below ----
Today is {date}. User: {user_name}
Question: {question}
```

## 3. Cost calculator with 1-hour TTL
```python
def simulate_ttl(n=200, hours=3, ttl_min=5, write_mult=1.25):
    gap = hours * 60 / n                      # minutes between requests
    last, cost = None, 0.0
    t_static = tokens(STATIC)
    for i in range(n):
        now = i * gap
        if last is not None and now - last <= ttl_min:
            cost += t_static * 0.10           # read (refreshes the timer)
        else:
            cost += t_static * write_mult     # write
        last = now
        cost += tokens(dynamic(i))
    return cost
print(simulate_ttl(ttl_min=5), simulate_ttl(ttl_min=60, write_mult=2.0))
```
With a request every ~0.9 minutes the 5-minute cache never expires, so it is cheaper (writes cost 1.25× vs 2×). The 1-hour cache wins only when gaps between requests are longer than 5 minutes.

## 4. Tool descriptions
Any rewrite that names the time frame ("now/today" vs "tomorrow/weekend/next week") and the money-vs-shipping split reaches ≥ 80%. The hardest case is usually "Will it rain this weekend?" because "rain" overlaps with the current-weather tool — the fix is a when-NOT sentence and future-time words in the forecast description.

## 5. Invoice schema
```python
class Line(BaseModel):
    item: str; qty: int = Field(gt=0); unit_price: float = Field(ge=0)
class Invoice(BaseModel):
    vendor: str; date: str; currency: Literal["TWD", "INR", "USD"]; total: float; lines: list[Line]
def invoice_checks(inv: Invoice) -> list[str]:
    issues = []
    if abs(sum(l.qty * l.unit_price for l in inv.lines) - inv.total) > 0.01:
        issues.append("total != sum of lines")
    if inv.date > "2026-12-31":
        issues.append("date in the future")
    return issues
```

## 6. Preflight
```python
def preflight(req, model):
    w = []
    msgs = req.get("messages", [])
    if msgs and msgs[-1]["role"] == "assistant" and "claude" in model:
        w.append("prefill: last message is assistant (400 on Claude 4.6+)")
    if req.get("thinking") and req.get("max_tokens", 0) < 1000:
        w.append("max_tokens too small for thinking")
    if re.search(r"\d{4}-\d{2}-\d{2}|today is", str(req.get("system", ""))[:200], re.I):
        w.append("date/time near the start of the system prompt breaks caching")
    return w
```

## 7. Optimiser honesty
Typical result: train accuracy climbs to 100% quickly; test accuracy rises, then flattens or wobbles. More search finds prompts that fit the six train cases perfectly, including quirks that do not generalise. That is overfitting: report the test score and keep the test set untouched.

## 8–10
These depend on your model and key, so there is no single answer. A good report has: the table of raw results, the setting you recommend, and one sentence of evidence for it. Marking guide: correct setup (30%), honest numbers (40%), clear recommendation (30%).
