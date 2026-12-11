# Module 08 Advanced — Prompt Engineering for Production

The main Module 08 lesson taught you to write, test and defend prompts. This advanced part covers what changes when a prompt runs **thousands of times a day inside a product**: new kinds of models, money, tools, guaranteed formats, automatic tuning, images and switching providers.

> **Fast-changing topic.** API parameter names and model rules in this file were checked against the official docs in December 2026. Always re-check the provider docs linked in [resources.md](resources.md) before you ship.

---

## 0. Key words first

- **Reasoning model** (or "thinking model") — a model that writes a hidden or visible chain of reasoning before its answer. Examples: OpenAI's o-series and GPT-5-family reasoning modes, Claude with adaptive thinking.
- **Effort** — a setting on newer APIs that controls how much the model thinks: more effort means better answers on hard tasks, but more tokens, time and money.
- **Prefix** — the beginning of a prompt. In "ABCDE", "ABC" is a prefix.
- **Prompt caching** — the provider remembers the work it did on a prompt prefix it has seen recently, so the next request with the same prefix is cheaper and faster.
- **Tool / function calling** — the model replies with "call this function with these arguments" instead of text; your code runs the function and sends back the result.
- **JSON Schema** — a standard way to describe the shape of JSON data ("an object with a `label` string that must be one of A, B, C").
- **Constrained decoding** — the provider only lets the model pick tokens that keep the output valid against your schema. The output cannot break the format.
- **Prefill** — writing the first words of the model's reply yourself (an old trick; now blocked on many new models).
- **Stop sequence** — a string that makes the model stop writing as soon as it produces it.
- **Prompt optimiser** — a program that rewrites and tests prompts automatically to raise a score you define.
- **Multimodal** — input that mixes text with images, PDFs or audio.
- **Portability** — how well a prompt keeps working when you change the model or provider.

---

## 1. Prompting reasoning models

**Analogy:** a normal model is a fast intern who answers immediately; you help by saying "work it out step by step". A reasoning model is a senior engineer who already works it out before speaking. Telling the senior engineer *how* to think, line by line, often slows them down.

### What changed
- OpenAI's reasoning guide says its reasoning models and its GPT models **need different prompts**, and that reasoning models do best with simple, direct prompts. Classic tricks like "think step by step" may not help and can hurt.
- Anthropic's thinking tips say Claude often does better with a **high-level instruction to think deeply** than with a prescriptive step-by-step recipe. Start general, read the thinking, then add specific guidance only where it goes wrong.
- On recent Claude models the main lever is the **effort** parameter (`low`, `medium`, `high`, `xhigh`, `max`), not a hand-set token budget. Manual thinking budgets were removed on newer models.

### Rules of thumb
| Do | Avoid |
|---|---|
| State the **goal, constraints and success criteria** clearly | "Think step by step" on a model that already reasons |
| Give the facts it needs (context still matters!) | Long, rigid reasoning recipes as a first attempt |
| Turn **effort up** for hard tasks, **down** for simple fast ones | Prompting "please think harder" instead of raising effort |
| Use examples of *good final answers* | Pasting the model's own thinking back into the next prompt |
| Leave room in `max_tokens` (thinking uses tokens) | Tiny `max_tokens` that cuts off the thinking |

**Engineering pattern:** use a reasoning model to **plan** and a fast cheap model to **execute** the simple steps. OpenAI's guide describes exactly this split.

---

## 2. Prompt caching: order your prompt for cost

**Analogy:** a chef preps the sauce once in the morning and reuses it for every plate. If you change the sauce recipe for each customer, nothing can be prepped ahead. Caching only reuses the **exact same start** of a prompt.

![Cache-friendly prompt order](images/cache_prefix.png)

### How it works (both big providers)
- The cache matches an **exact prefix**. One changed character early in the prompt makes everything after it a miss.
- **Anthropic:** you mark what to cache with `cache_control` — either one field at the top level (automatic) or on specific blocks (explicit breakpoints). The prefix covers tools, then system, then messages. Price multipliers: 5-minute cache write = 1.25× input price, 1-hour write = 2×, cache read = **0.1×**.
- **OpenAI:** caching is **automatic** for supported models once the prompt is at least about 1,024 tokens; the response's usage data has a `cached_tokens` field.
- Both have a **minimum length**: short prompts are not cached.

### The rule: static first, dynamic last
```
[tool definitions]  ← never change        ┐
[system prompt]     ← rarely changes       ├ cached prefix
[few-shot examples] ← fixed                ┘
[retrieved docs / today's date / user]  ← changes every call
```
Common cache-killers: a timestamp in the system prompt, shuffling tool order, changing the `tool_choice` or effort setting between calls, putting the user's name at the top.

**Notebook 05, section 2** simulates 200 requests and shows the cost difference between a cache-friendly and a cache-hostile prompt layout.

---

## 3. Prompts for tool calling

The model decides **whether and which** tool to call from three things only: the tool's **name**, **description** and **input schema**. The description *is* a prompt.

![How a model picks a tool](images/tool_choice.png)

Anthropic's tool docs call the description by far the most important factor in tool performance and suggest at least **3–4 sentences** per tool. A good description says:
1. **What** the tool does.
2. **When to use it — and when not to** (point to the right tool instead).
3. What **each parameter** means, with formats and units.
4. What the tool **returns**, and its limits.

| Weak | Strong |
|---|---|
| `"description": "Gets weather"` | `"Returns the current weather for one city: temperature in °C, conditions, wind. Use when the user asks about weather now or today. Do NOT use for forecasts beyond today — use get_forecast. 'city' is the city name in English, e.g. 'Taipei'."` |

More tool tips:
- Use **`enum`** for fixed choices (`"unit": {"enum": ["celsius","fahrenheit"]}`).
- For complex inputs, add **example inputs** (Anthropic supports an `input_examples` field).
- Turn on **strict mode** (`strict: true`) so tool arguments must match the schema.
- `tool_choice` can force "use some tool" or "use this exact tool".
- If the agent keeps choosing the wrong tool, **fix the descriptions first**, then the system prompt.

**Notebook 05, section 3** measures routing accuracy with vague vs detailed descriptions (using an offline stand-in router).

---

## 4. Guaranteed formats: structured outputs, prefill and stop sequences

### Structured outputs replace format tricks
Module 08 taught "ask for JSON, validate with Pydantic, retry". Many APIs can now **guarantee** the format:
- **Claude:** JSON outputs via `output_config.format` with `type: "json_schema"`, and **strict tool use** for tool arguments. Anthropic says these use constrained decoding, so the reply always parses.
- **OpenAI:** Structured Outputs with a JSON schema (`response_format` / `text.format`, depending on the API).

Still validate the **meaning** in your code (is the date in the future? is the price positive?) — a schema guarantees shape, not truth.

### Prefill — know it, but don't build on it
Prefill meant putting the start of the answer (e.g. `{`) in the last assistant message. **Claude 4.6 and newer models reject this with a 400 error** ("conversation must end with a user message"). Anthropic recommends structured outputs and system-prompt instructions instead. Old tutorials still teach prefill; when you upgrade a model, search your code for it.

### Stop sequences
A stop sequence (e.g. `"</answer>"`) ends generation early. Use it to cut cost on long outputs or to stop after one item. Remember the stop string itself is usually *not* included in the reply.

---

## 5. Automatic prompt optimisation

**Analogy:** instead of tasting and re-salting a soup by hand forever, you write down what "delicious" means, cook 20 versions with different recipes, and keep the best — then check it on new tasters.

![Prompt optimisation loop](images/optimizer_loop.png)

Hand-tuned prompts break when you change models. **DSPy** (Stanford) treats prompts as parameters of a program and tunes them against a **metric** on your data:
- **MIPROv2** searches instructions and few-shot examples together.
- **GEPA** rewrites instructions using written feedback on failures; its paper reports beating MIPROv2 by over 10% on several tasks.
- **SIMBA** and others also exist; no optimiser wins on every task — try more than one.

What you need before optimising:
1. A **train set** and a separate **test set** (from Module 08's evaluation lesson).
2. A **metric** a program can compute (exact match, F1, a rubric score, an LLM-judge score).
3. A budget — every candidate costs model calls.

The danger is **overfitting**: a prompt that aces the examples it was tuned on but fails on new ones. Always report the score on the held-out test set.

**Notebook 05, section 5** runs a tiny search over tool descriptions offline and shows both train and test scores.

---

## 6. Multimodal prompting (images and PDFs)

- Put **images and documents before the question**. Anthropic's vision guide recommends image-then-text, the same rule as long documents.
- Refer to visuals precisely: "In the chart, what is the value for 2024?", "Image 2 is the invoice; image 1 is the purchase order."
- For **charts and slide decks**, sending the PDF (text + page images) often beats plain text extraction.
- Pair image input with **structured outputs** for extraction (invoices, forms, receipts).
- Images cost tokens — resize large images and do not send the same one twice (cache it, or use a files API).

---

## 7. Portability: one prompt, many models

The same prompt can behave differently on GPT, Claude, Gemini or an open model — different instruction-following strictness, verbosity, formatting habits and default thinking.

**Engineering habits:**
1. Keep **one test set** and run it on every model you might use (Module 08 notebook 04 built one).
2. Keep provider details in **one adapter** (like `code/llm_client.py`), not scattered through your app.
3. Keep **prompt templates versioned** so you can hold a per-model variant if needed.
4. Re-test after **every model upgrade**, even "minor" ones — the providers publish migration guides for a reason.
5. Write a **portability matrix**: rows = test cases, columns = models, cells = pass/fail.

---

## 8. Common mistakes (and fixes)

1. **"Think step by step" on a reasoning model.** Fix: remove it; raise effort instead; read the guide for that model.
2. **Timestamp at the top of the system prompt.** Fix: move dynamic values to the end so the prefix stays cacheable.
3. **One-line tool descriptions.** Fix: 3–4 sentences with when-not-to-use.
4. **Prefill in code after a model upgrade → 400 errors.** Fix: structured outputs.
5. **Trusting schema-valid JSON as correct.** Fix: validate business rules too.
6. **Optimising on the test set.** Fix: separate train and test; report test.
7. **Question before a 50-page PDF.** Fix: document first, question last.
8. **Assuming a prompt works on a new model.** Fix: run the portability matrix.

---

## 9. Glossary

| Term | Meaning |
|---|---|
| Reasoning model | Model that reasons before answering |
| Effort | Setting for how much a model thinks |
| Prompt caching | Reusing work on an identical prompt prefix |
| Cache write / read | First time storing a prefix (costs a bit more) / reusing it (much cheaper) |
| Tool description | The text a model reads to decide when to call a tool |
| `tool_choice` | API setting that allows, forces or forbids tool calls |
| Structured outputs | API feature that guarantees JSON matching a schema |
| Strict tool use | Tool arguments guaranteed to match the schema |
| Prefill | Pre-writing the start of the reply (blocked on newer Claude models) |
| Stop sequence | Text that ends generation |
| DSPy / MIPROv2 / GEPA | Library and algorithms for automatic prompt optimisation |
| Overfitting | Doing well on tuning data, badly on new data |
| Portability matrix | Table of test results per model |
