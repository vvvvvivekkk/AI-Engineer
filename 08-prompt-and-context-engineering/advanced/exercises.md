# Module 08 Advanced — Exercises

Easy → hard. Exercises 1–7 run offline using notebook 05's code. 8–10 are better with an API key. Solutions: [solutions/solutions.md](solutions/solutions.md).

### 1. Lint three prompts (easy)
Write three prompts you would send to a reasoning model (one bad, one OK, one great). Run `lint_for_reasoning()` on each. Add **one new smell pattern** of your own to `SMELLS` and show it firing.

### 2. Find the cache killers (easy)
This system prompt is sent on every call. List everything that breaks caching and rewrite it in cache-friendly order:
```
Today is {date}. Hello {user_name}!
You are ShopBot. [2,000 tokens of policies]
Tools: {tools shuffled randomly each call}
Question: {question}
```

### 3. Cost calculator (easy–medium)
Change `simulate()` so it also models the **1-hour cache** (write = 2×, read = 0.1×). With 200 requests spread over 3 hours, which TTL is cheaper? Explain in two sentences.

### 4. Rewrite four tool descriptions (medium)
Rewrite `VAGUE` yourself (without copying `DETAILED`) using what / when / when-NOT / params. Your goal: ≥ 80% on `TESTS` with the stand-in router. Which request was hardest, and why?

### 5. Schema + business rules (medium)
Design a Pydantic schema for **invoice extraction** (vendor, date, total, currency, line items). Add two business-rule checks the schema cannot express (e.g. total = sum of line items). Test with one valid and two broken replies.

### 6. Upgrade safety check (medium)
Write `preflight(request: dict, model: str) -> list[str]` that warns about: prefill on new Claude models, `max_tokens` below 1,000 when thinking is on, and a timestamp inside the first 200 characters of the system prompt.

### 7. Optimiser honesty (medium–hard)
Run section 5 with budgets of 10, 50, 300 and 1,000 candidates. Plot **train** and **test** accuracy against budget. Does more search always help the test score? Write three sentences on overfitting.

### 8. Effort sweep (hard, needs a key)
Pick five questions (two easy, three hard). Run them at effort `low`, `medium` and `high`. Record accuracy, output tokens and latency in a table. Recommend one effort level for a customer-support bot and one for a code-review agent.

### 9. Image-first vs text-first (hard, needs a key)
Use three chart images. Ask the same question with the image first and with the question first, five times each. Compare correctness. Report what you found — even "no difference" is a valid result.

### 10. Portability matrix (hard, needs keys for 2 providers or 1 provider + Ollama)
Take your Module 08 test set (10+ cases). Run it on two different models through one adapter. Build the pass/fail matrix, fix the worst failure in the adapter or the prompt, and re-run. Keep both matrices in your report.
