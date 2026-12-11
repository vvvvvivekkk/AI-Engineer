"""
build.py - regenerate diagrams, notebook, slides and PDF for Module 08 Advanced.

    python 08-prompt-and-context-engineering/advanced/build.py
"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from build_kit import mermaid, notebook, slides, pdf_from_markdown  # noqa: E402

IMG = HERE / "images"
NAME = "08-advanced-prompt-engineering"

MERMAID = {
    "cache_prefix": """
flowchart LR
  A[Tool definitions] --> B[System prompt]
  B --> C[Few-shot examples]
  C --> D[Retrieved docs]
  D --> E[User question]
  subgraph cached[Same every call: CACHED, about 0.1x price]
    A
    B
    C
  end
  subgraph fresh[Changes every call: full price]
    D
    E
  end
""",
    "tool_choice": """
flowchart LR
  Q[User request] --> M((Model))
  N[Tool names] --> M
  D[Tool descriptions: what, when, when NOT, params] --> M
  S[Input schemas + enums] --> M
  M --> T{Call a tool?}
  T -- yes --> C[Tool + arguments]
  T -- no --> R[Text answer]
""",
    "optimizer_loop": """
flowchart LR
  P[Starting prompt] --> G[Generate candidate prompts]
  G --> E[Score each on TRAIN set with your metric]
  E --> K[Keep the best]
  K --> G
  K --> F[Final check on held-out TEST set]
""",
}

# ------------------------------------------------------------------ notebook
NB = [
    ("md", """# Notebook 05 — Advanced prompt engineering (offline)

Seven short experiments that match `concepts.md`:

1. Linting prompts for reasoning models
2. Prompt caching: cost of good vs bad prompt order
3. Tool descriptions: vague vs detailed
4. Structured outputs, prefill and stop sequences
5. A tiny prompt optimiser (train vs test)
6. Multimodal: image-first message payloads
7. Portability matrix across models

**No API key needed.** Where a real model call is useful, the code is shown and only runs if you set `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`. The offline parts use small, clearly labelled **stand-ins** (simple Python functions that behave like a model in one narrow way), so the *engineering idea* is visible without paying for calls."""),
    ("md", "## 0. Setup\nWe only use the Python standard library plus `pydantic` and `matplotlib` (both preinstalled on Colab)."),
    ("code", """import os, re, json, base64, io, random, hashlib, itertools   # standard library tools
import matplotlib.pyplot as plt                                    # charts
from pydantic import BaseModel, Field, ValidationError              # schemas + validation
from typing import Literal

HAS_ANTHROPIC = bool(os.getenv("ANTHROPIC_API_KEY"))               # True only if you set a key
HAS_OPENAI = bool(os.getenv("OPENAI_API_KEY"))
print("Anthropic key:", HAS_ANTHROPIC, "| OpenAI key:", HAS_OPENAI)"""),

    # ---------------- 1
    ("md", """## 1. Linting prompts for reasoning models

A **linter** is a program that reads code (here: a prompt) and warns about risky patterns. Reasoning models already think before answering, so instructions that micromanage thinking are a smell. Our linter flags them and suggests the fix."""),
    ("code", """SMELLS = {   # pattern -> advice
    r"think step[- ]by[- ]step|let'?s think": "Reasoning models already think. Remove this; raise effort instead.",
    r"explain your reasoning|show (your )?work": "Ask for the final answer + a short justification only if users need it.",
    r"step 1[:.].*step 2[:.].*step 3[:.]": "Rigid reasoning recipe. Start with a high-level goal; add steps only where it fails.",
    r"think (harder|more|longer)": "Use the effort setting, not words, to control thinking depth.",
}

def lint_for_reasoning(prompt: str) -> list[str]:
    \"\"\"Return a list of warnings for prompts aimed at reasoning models.\"\"\"
    p = prompt.lower().replace("\\n", " ")
    return [advice for pat, advice in SMELLS.items() if re.search(pat, p)]

prompts = {
    "old-school": "You are a tax expert. Think step by step. Step 1: read. Step 2: list rules. Step 3: decide. Explain your reasoning.",
    "modern":     "Goal: decide if this expense is deductible under the attached policy. Constraints: cite the policy section. Output: YES/NO + one-line reason.",
}
for name, p in prompts.items():
    print(f"--- {name}:", lint_for_reasoning(p) or "OK ✅")"""),
    ("md", "The real call below shows where **effort** goes in each API (it runs only with a key). Parameter names change — check the docs before using."),
    ("code", """anthropic_request = dict(
    model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"),     # check the models page for current names
    max_tokens=4000,                                            # leave room: thinking uses tokens too
    thinking={"type": "adaptive"},                              # the model decides when/how much to think
    output_config={"effort": "low"},                            # low = fast/cheap, high = deeper
    messages=[{"role": "user", "content": prompts["modern"]}],
)
openai_request = dict(
    model=os.getenv("OPENAI_MODEL", "gpt-5.6"),
    reasoning={"effort": "low"},                                # Responses API reasoning effort
    input=prompts["modern"],
)
if HAS_ANTHROPIC:
    import anthropic
    r = anthropic.Anthropic().messages.create(**anthropic_request)
    print([b.type for b in r.content], r.usage)
elif HAS_OPENAI:
    from openai import OpenAI
    r = OpenAI().responses.create(**openai_request)
    print(r.output_text[:300])
else:
    print("No key: here is the request we WOULD send to Anthropic:\\n", json.dumps(anthropic_request, indent=1)[:600])"""),

    # ---------------- 2
    ("md", """## 2. Prompt caching: order your prompt for cost

We simulate 200 requests. Each prompt has a big **static** part (tools + system + examples, ~2,500 tokens) and a small **dynamic** part (timestamp + user question, ~150 tokens).

- **Layout A (cache-friendly):** static first, dynamic last.
- **Layout B (cache-hostile):** timestamp first — so the prefix changes every call.

The simulator follows the published rules: exact-prefix match, minimum 1,024 tokens, cache **write = 1.25×**, cache **read = 0.1×** the normal input price (Anthropic's 5-minute cache)."""),
    ("code", """def tokens(text): return int(len(text.split()) * 1.3)            # rough rule: ~1.3 tokens per English word

STATIC = ("TOOL get_order ... " * 400) + ("SYSTEM You are a support agent ... " * 150)   # ~2,500 tokens of fixed text
def dynamic(i): return f"TIME 2026-12-12T10:{i%60:02d} USER question number {i} about my order"

def simulate(layout, n=200, price=1.0, min_cache=1024):
    cache, cost, hits = set(), 0.0, 0
    for i in range(n):
        parts = [STATIC, dynamic(i)] if layout == "A" else [dynamic(i), STATIC]
        first = parts[0]                                           # the cacheable prefix candidate
        key = hashlib.md5(first.encode()).hexdigest()
        t_first, t_rest = tokens(first), tokens(parts[1])
        if t_first >= min_cache and key in cache:                  # cache READ
            cost += t_first * price * 0.10; hits += 1
        elif t_first >= min_cache:                                 # cache WRITE (first time)
            cost += t_first * price * 1.25; cache.add(key)
        else:                                                      # too short to cache
            cost += t_first * price
        cost += t_rest * price                                     # the rest is always full price
    return cost, hits

base_cost = sum(tokens(STATIC) + tokens(dynamic(i)) for i in range(200))   # no caching at all
a_cost, a_hits = simulate("A"); b_cost, b_hits = simulate("B")
print(f"No cache: {base_cost:,.0f} token-units")
print(f"Layout A (static first): {a_cost:,.0f}  -> {a_hits} cache hits, saves {1-a_cost/base_cost:.0%}")
print(f"Layout B (time first):   {b_cost:,.0f}  -> {b_hits} cache hits, saves {1-b_cost/base_cost:.0%}")"""),
    ("md", "A chart makes the point for a slide or a code review:"),
    ("code", """plt.figure(figsize=(6, 3.2))
plt.bar(["No cache", "A: static first", "B: time first"], [base_cost, a_cost, b_cost],
        color=["#999999", "#2e7d32", "#c62828"])
plt.ylabel("relative input cost"); plt.title("Same content, different order")
plt.tight_layout(); plt.show()"""),

    # ---------------- 3
    ("md", """## 3. Tool descriptions: vague vs detailed

A model picks tools by reading names and descriptions. Our **stand-in router** imitates that in the simplest way: it scores word overlap between the request and each description and picks the highest. Real models are far smarter, but they share the core dependency: **the description is the only information about the tool.**"""),
    ("code", """STOP = set("a an the to of for and or is are my me i you it in on at what how do does can please this that with be".split())
def words(t): return {w.rstrip("s") for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP}

def route(request, tools):
    scores = {name: len(words(request) & words(desc)) for name, desc in tools.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "none"

VAGUE = {
    "get_weather":  "Gets weather.",
    "get_forecast": "Forecast tool.",
    "track_order":  "Orders.",
    "refund_order": "Refunds.",
}
DETAILED = {
    "get_weather":  "Current weather right now or today for one city: temperature, rain, wind. Use for today only, not for tomorrow or next week.",
    "get_forecast": "Weather forecast for future days: tomorrow, weekend, next week. Use when the user asks about later days.",
    "track_order":  "Shipping status of an order: where is my package, delivery date, courier, tracking number. Do not use for money back.",
    "refund_order": "Money back for an order: refund, return, cancel and get paid back, damaged or wrong item.",
}
TESTS = [("Is it raining in Taipei right now?", "get_weather"), ("Will it rain this weekend?", "get_forecast"),
         ("Where is my package?", "track_order"), ("I want my money back, the cup arrived broken", "refund_order"),
         ("What's the temperature today in Delhi?", "get_weather"), ("Forecast for next week in Tokyo", "get_forecast"),
         ("When will my delivery arrive?", "track_order"), ("Cancel and refund order 123", "refund_order"),
         ("Is it windy outside now?", "get_weather"), ("Courier tracking number please", "track_order")]

def accuracy(tools, tests=TESTS):
    return sum(route(q, tools) == gold for q, gold in tests) / len(tests)

print(f"Vague descriptions:    {accuracy(VAGUE):.0%} correct")
print(f"Detailed descriptions: {accuracy(DETAILED):.0%} correct")
for q, gold in TESTS[:4]:
    print(f"  {q!r:48} vague→{route(q, VAGUE):13} detailed→{route(q, DETAILED)}")"""),
    ("md", "Here is the same detailed tool written as a real **Anthropic** tool definition, with an `enum` and strict mode:"),
    ("code", """weather_tool = {
    "name": "get_weather",
    "description": ("Returns the CURRENT weather for one city: temperature in °C, conditions and wind. "
                    "Use when the user asks about weather now or today. "
                    "Do NOT use for future days — use get_forecast instead. "
                    "Returns an error if the city is unknown."),
    "strict": True,                                             # arguments must match the schema exactly
    "input_schema": {
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "City name in English, e.g. 'Taipei'"},
            "unit": {"type": "string", "enum": ["celsius", "fahrenheit"], "description": "Temperature unit"},
        },
        "required": ["city", "unit"],
        "additionalProperties": False,
    },
}
print(json.dumps(weather_tool, indent=1, ensure_ascii=False)[:500])"""),

    # ---------------- 4
    ("md", """## 4. Structured outputs, prefill and stop sequences

**4a. Schema first.** We describe the answer with Pydantic and turn it into a JSON Schema — the same object you pass to the provider's structured-output feature."""),
    ("code", """class Ticket(BaseModel):
    category: Literal["billing", "shipping", "technical", "other"]
    urgency: int = Field(ge=1, le=5, description="1 = low, 5 = emergency")
    summary: str = Field(max_length=120)

schema = Ticket.model_json_schema()
claude_payload = {"output_config": {"format": {"type": "json_schema", "schema": schema}}}   # Claude JSON outputs
openai_payload = {"text": {"format": {"type": "json_schema", "name": "ticket", "schema": schema, "strict": True}}}  # OpenAI Responses
print(json.dumps(schema, indent=1)[:400])"""),
    ("md", "**4b. Shape is guaranteed, meaning is not.** Even a perfectly valid object can break a business rule, so keep your own checks."),
    ("code", """replies = ['{"category":"billing","urgency":5,"summary":"Charged twice"}',
           '{"category":"billing","urgency":5,"summary":"Asked about our opening hours"}']   # valid shape, silly urgency

def business_check(t: Ticket) -> list[str]:
    issues = []
    if t.urgency == 5 and not re.search(r"charge|down|outage|security|fraud", t.summary.lower()):
        issues.append("urgency 5 without an emergency keyword — send to human review")
    return issues

for r in replies:
    t = Ticket.model_validate_json(r)                           # passes: the shape is fine
    print(t.summary, "->", business_check(t) or "OK")"""),
    ("md", "**4c. Prefill check.** Newer Claude models (4.6+) return a 400 error when the last message is an assistant message. A tiny guard saves a production outage after a model upgrade."),
    ("code", """def check_no_prefill(messages, model):
    if messages and messages[-1]["role"] == "assistant":
        raise ValueError(f"{model}: conversation ends with an assistant message (prefill). "
                         "Use structured outputs or system-prompt instructions instead.")
    return "ok"

old_style = [{"role": "user", "content": "Classify: charged twice"}, {"role": "assistant", "content": "{"}]
try:
    check_no_prefill(old_style, "claude-sonnet-5-5")
except ValueError as e:
    print("Caught:", e)"""),
    ("md", "**4d. Stop sequences** end the reply when a marker appears. We imitate the provider behaviour: text is cut *before* the stop string."),
    ("code", """def apply_stop(text, stops):
    cut = min([text.find(s) for s in stops if s in text], default=len(text))
    return text[:cut]

raw = "<answer>Refund approved</answer> Also, here are 10 more tips you did not ask for..."
print(repr(apply_stop(raw, ["</answer>"])))"""),

    # ---------------- 5
    ("md", """## 5. A tiny prompt optimiser (train vs test)

This is the **DSPy idea in 30 lines**: generate candidate prompts, score them on a **train** set with a metric, keep the best, then check on a **test** set it never saw.

Our "prompt" is the set of tool descriptions; our "model" is the stand-in router; the metric is routing accuracy. Each candidate description is built from optional pieces (what / when / when-not / examples)."""),
    ("code", """PIECES = {
    "get_weather":  ["current weather temperature", "use for now or today", "not tomorrow", "e.g. raining windy outside hot"],
    "get_forecast": ["weather forecast", "use for future days tomorrow weekend next week", "not today", "e.g. will it rain later"],
    "track_order":  ["order shipping status", "use for where is package delivery courier", "not refunds", "e.g. tracking number arrive"],
    "refund_order": ["refund money back", "use for return cancel paid back", "not shipping status", "e.g. broken damaged wrong item"],
}
TRAIN, TEST = TESTS[:6], TESTS[6:] + [("Is it hot outside today?", "get_weather"), ("Package delivery date?", "track_order")]

def candidates():
    combos = [c for r in range(1, 5) for c in itertools.combinations(range(4), r)]   # which pieces to include
    for picks in itertools.product(combos, repeat=4):                                  # one combo per tool
        yield {tool: " ".join(PIECES[tool][i] for i in pick) for tool, pick in zip(PIECES, picks)}

random.seed(0)
pool = random.sample(list(candidates()), 300)          # budget: 300 candidates (each would cost real API calls!)
scored = sorted(((accuracy(c, TRAIN), c) for c in pool), key=lambda x: -x[0])
best_train, best = scored[0]
print(f"Searched {len(pool)} candidates. Best TRAIN accuracy: {best_train:.0%}")
print(f"Same prompt on held-out TEST: {accuracy(best, TEST):.0%}   <- the number you report")
print("Vague baseline on TEST:", f"{accuracy(VAGUE, TEST):.0%}")"""),
    ("md", "The real thing with **DSPy** looks like this (needs `pip install dspy` and a key, so it only runs if you have one):"),
    ("code", """DSPY_EXAMPLE = '''
import dspy
dspy.configure(lm=dspy.LM("anthropic/claude-haiku-5-5"))        # any supported model id
classify = dspy.Predict("request -> tool: str")
trainset = [dspy.Example(request=q, tool=t).with_inputs("request") for q, t in TRAIN]
metric = lambda ex, pred, trace=None: ex.tool == pred.tool
optimized = dspy.MIPROv2(metric=metric, auto="light").compile(classify, trainset=trainset)
# or: dspy.GEPA(metric=..., auto="light", reflection_lm=...).compile(classify, trainset=..., valset=...)
'''
print(DSPY_EXAMPLE)"""),

    # ---------------- 6
    ("md", """## 6. Multimodal: image-first message payloads

We draw a small chart, encode it as **base64** (text that represents binary data) and build a message that puts the **image before the question**, as the vision guides recommend."""),
    ("code", """fig, ax = plt.subplots(figsize=(4, 2.4))
ax.bar(["2023", "2024", "2025"], [12, 19, 31], color="#5e35b1"); ax.set_title("Users (k)")
buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=80); plt.close(fig)
img_b64 = base64.b64encode(buf.getvalue()).decode()

message = {"role": "user", "content": [
    {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": img_b64}},   # 1) image first
    {"type": "text", "text": "From the chart: what was the growth from 2024 to 2025, in %? Answer with one number."},  # 2) question last
]}
print("image bytes:", len(buf.getvalue()), "| content order:", [c["type"] for c in message["content"]])
if HAS_ANTHROPIC:
    import anthropic
    r = anthropic.Anthropic().messages.create(model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
                                              max_tokens=200, messages=[message])
    print(r.content[-1].text)"""),

    # ---------------- 7
    ("md", """## 7. Portability matrix

Different models have different habits. We simulate three **stand-in models** with habits seen in real life — one wraps JSON in markdown fences, one adds a friendly preamble, one returns clean JSON — and run the same test set through all of them. Then we fix the problem **once, in the adapter**, and re-run."""),
    ("code", """def model_clean(task):    return json.dumps({"category": task})
def model_fenced(task):   return "```json\\n" + json.dumps({"category": task}) + "\\n```"
def model_chatty(task):   return "Sure! Here is the JSON you asked for: " + json.dumps({"category": task})
MODELS = {"model_clean": model_clean, "model_fenced": model_fenced, "model_chatty": model_chatty}
CASES = ["billing", "shipping", "technical"]

def strict_parse(text):  return json.loads(text)["category"]
def robust_parse(text):                                        # the adapter fix: find the JSON object
    m = re.search(r"\\{.*\\}", text, re.S)
    return json.loads(m.group(0))["category"]

def matrix(parser):
    rows = []
    for name, fn in MODELS.items():
        ok = 0
        for c in CASES:
            try: ok += parser(fn(c)) == c
            except Exception: pass
        rows.append((name, f"{ok}/{len(CASES)}"))
    return rows

print("strict parser :", matrix(strict_parse))
print("robust adapter:", matrix(robust_parse))
print("Better still: use the provider's structured-output feature so the format is guaranteed.")"""),
    ("md", """## Recap

| # | Idea | One-line takeaway |
|---|---|---|
| 1 | Reasoning models | Goal + constraints; control depth with effort, not "think step by step" |
| 2 | Caching | Static first, dynamic last |
| 3 | Tool prompts | Descriptions decide routing — be specific, say when NOT to use |
| 4 | Formats | Structured outputs > prefill; still validate meaning |
| 5 | Optimisers | Metric + train/test split; report test |
| 6 | Multimodal | Image/document first, question last |
| 7 | Portability | Same test set on every model; fix in one adapter |

Next: `exercises.md`."""),
]

# ------------------------------------------------------------------ slides
def deck():
    I = lambda n: str(IMG / f"{n}.png")
    return {
        "title": "Module 08 Advanced - Prompt Engineering for Production",
        "subtitle": "Python to Pro AI Engineer curriculum",
        "slides": [
            {"title": "Why an advanced part?",
             "bullets": ["Prompts in products run thousands of times a day", "New model types: reasoning / thinking models",
                         "Money: caching changes the bill", "Agents: tool descriptions ARE prompts",
                         "Models change every few months"],
             "notes": "Open with the contrast: a chat prompt is written once and read once. A production prompt is a piece of code that runs thousands of times, costs money each time and must survive model upgrades. Today we cover seven skills that come from that difference."},
            {"title": "1 Reasoning models think first",
             "bullets": ["Fast model = intern; reasoning model = senior engineer", "Give goal, constraints, success criteria",
                         "Skip 'think step by step' - may not help, can hurt", "Control depth with the EFFORT setting",
                         "Leave room in max_tokens"],
             "notes": "OpenAI's and Anthropic's guides both say reasoning models need different prompts. Show the linter in notebook 05 section 1 flagging an old-school prompt. Stress: context still matters; only the micromanagement of thinking goes away."},
            {"title": "Plan with a reasoner, execute with a fast model",
             "bullets": ["Reasoning model: plans, decides, handles ambiguity", "Fast model: simple, well-defined steps",
                         "Mix them in one workflow", "Measure cost and quality on your test set"],
             "notes": "This split is described in OpenAI's reasoning best-practices guide. It is also how many agent systems are built: an expensive planner and cheap workers."},
            {"title": "2 Prompt caching", "image": I("cache_prefix"),
             "bullets": ["Exact prefix match only", "Cache read about 0.1x price (Anthropic)"],
             "notes": "Chef analogy: prep the sauce once, reuse it all day. Anthropic: cache_control marks what to cache; writes cost 1.25x for 5 minutes, reads 0.1x. OpenAI: automatic above about 1,024 tokens, check cached_tokens in usage."},
            {"title": "Cache killers",
             "bullets": ["Timestamp at the top of the system prompt", "Shuffling tool order",
                         "Changing tool_choice or effort between calls", "User name in the first line",
                         "Prompt shorter than the minimum length"],
             "notes": "Run notebook 05 section 2: same content, two orders, very different bills. Ask students to find the cache killer in a sample prompt."},
            {"title": "3 Tool descriptions are prompts", "image": I("tool_choice"),
             "bullets": ["Model sees only name, description, schema"],
             "notes": "Anthropic's docs call the description the most important factor in tool performance. Walk the diagram: all the model knows about a tool is on the left."},
            {"title": "Writing a good tool description",
             "bullets": ["What it does", "When to use it - and when NOT", "Each parameter: meaning, format, unit",
                         "What it returns and its limits", "enum for fixed choices; strict mode on"],
             "code": '"description": "Returns CURRENT weather\n for one city. Use for today.\n Do NOT use for future days -\n use get_forecast."',
             "notes": "Aim for 3-4 sentences per tool. Show notebook 05 section 3: detailed descriptions route far more requests correctly than vague ones with the same stand-in router."},
            {"title": "4 Guaranteed formats",
             "bullets": ["Structured outputs: JSON that always matches your schema", "Claude: output_config.format + strict tools",
                         "OpenAI: Structured Outputs with a JSON schema", "Still validate MEANING in your code"],
             "notes": "Constrained decoding means the model cannot produce invalid JSON. But a valid object can still be wrong - urgency 5 for an opening-hours question. Notebook 05 section 4b."},
            {"title": "Prefill is gone on new Claude models",
             "bullets": ["Prefill = writing the start of the reply yourself", "Claude 4.6+ returns HTTP 400",
                         "Replace with structured outputs or system instructions", "Search your code before upgrading models"],
             "notes": "Many older tutorials still teach prefill. Show the guard function in notebook 05 section 4c. Stop sequences still work and are useful to cut long outputs."},
            {"title": "5 Let a program tune the prompt", "image": I("optimizer_loop"),
             "bullets": ["DSPy: MIPROv2, GEPA, SIMBA", "Needs a metric + train/test split"],
             "notes": "Soup analogy: define delicious, cook many versions, keep the best, then test on new tasters. GEPA's paper reports beating MIPROv2 on several tasks, but no optimiser always wins."},
            {"title": "Overfitting warning",
             "bullets": ["Great on tuning data, bad on new data", "Never tune on the test set",
                         "Report the TEST score", "Budget: every candidate costs API calls"],
             "notes": "Notebook 05 section 5 prints both train and test scores. Ask: which number goes in the report? The test score."},
            {"title": "6 Multimodal prompting",
             "bullets": ["Image or PDF first, question last", "Name images: 'Image 1 is the invoice'",
                         "Charts and slides: send the PDF", "Extraction: pair with structured outputs",
                         "Resize big images - they cost tokens"],
             "notes": "The vision guides recommend image-then-text, the same rule as long documents. Notebook 05 section 6 builds the payload."},
            {"title": "7 Portability",
             "bullets": ["Same prompt, different model, different behaviour", "One test set for every model",
                         "Provider details in ONE adapter", "Re-test after every model upgrade",
                         "Keep a portability matrix"],
             "notes": "Notebook 05 section 7 simulates three model habits: markdown fences, chatty preamble, clean JSON. A strict parser fails two of them; a fix in the adapter repairs all. Structured outputs are better still."},
            {"title": "Common mistakes",
             "bullets": ["'Think step by step' on a reasoning model", "Timestamp at the top (no caching)",
                         "One-line tool descriptions", "Prefill after a model upgrade",
                         "Trusting valid JSON as correct", "Optimising on the test set"],
             "notes": "Read each mistake and ask the class for the fix before revealing it. Fixes are in concepts.md section 8."},
            {"title": "Recap",
             "bullets": ["Reasoners: goal + effort", "Cache: static first", "Tools: describe when and when not",
                         "Formats: structured outputs", "Optimise with a metric, report test",
                         "Images first; re-test every model"],
             "notes": "One line per skill. These seven habits separate a prompt hobbyist from an AI engineer."},
            {"title": "Your turn",
             "bullets": ["Run notebook 05 top to bottom", "Exercises 1-4 in class", "Exercises 5-10 this week",
                         "Stretch: run DSPy on your Module 08 test set"],
             "notes": "Point to exercises.md and solutions/. If students have API keys, they should re-run sections 1, 6 and the DSPy example with a real model."},
        ],
    }


def main():
    for name, src in MERMAID.items():
        mermaid(src, IMG / f"{name}.png")
    notebook(NB, HERE / "notebooks" / "05-advanced-prompting.ipynb")
    slides(deck(), HERE / "slides" / f"{NAME}.pptx")
    pdf_from_markdown(HERE / "concepts.md", HERE / "pdf" / f"{NAME}-handout.pdf",
                      title="Module 08 Advanced - Prompt Engineering for Production")
    print("built", NAME)


if __name__ == "__main__":
    main()
