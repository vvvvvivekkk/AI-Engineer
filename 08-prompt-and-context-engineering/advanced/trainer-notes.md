# Module 08 Advanced — Trainer notes

## 1. After this session students can
- Adjust a prompt for a reasoning model and choose an effort level.
- Order a prompt so it caches, and estimate the saving.
- Write tool descriptions that make a model pick the right tool.
- Use structured outputs, explain why prefill is gone, and use stop sequences.
- Explain automatic prompt optimisation and the train/test rule.
- Build an image-first multimodal message.
- Build a portability matrix for two models.

## 2. Session plan (2 hours)
| Time | Activity | Materials | Notes for you |
|---|---|---|---|
| 0:00–0:10 | Hook: "a prompt that runs 10,000 times a day" — what changes? | Slide 1 | Collect answers: cost, reliability, upgrades |
| 0:10–0:25 | Reasoning models + effort | Slides 2–3, notebook §1 | Run the linter on a student's prompt |
| 0:25–0:45 | Caching | Slides 4–5, notebook §2 | Ask them to predict the saving before running |
| 0:45–1:05 | Tool descriptions | Slides 6–7, notebook §3 | Live: improve one vague description together |
| 1:05–1:10 | Break | | |
| 1:10–1:25 | Formats, prefill, stop sequences | Slides 8–9, notebook §4 | Show the 400 error text from the migration guide |
| 1:25–1:40 | Prompt optimisers | Slides 10–11, notebook §5 | Point at train vs test numbers |
| 1:40–1:50 | Multimodal + portability | Slides 12–13, notebook §6–7 | |
| 1:50–2:00 | Mistakes, recap, assign exercises | Slides 14–16 | |

**One-hour version:** reasoning models, caching and tool descriptions only (notebook §1–3); assign the rest as reading.

## 3. Common mistakes and fixes
1. **"So context doesn't matter for reasoning models."** Fix: only *thinking instructions* get simpler; facts and constraints still matter.
2. **Caching a prompt shorter than the minimum.** Fix: show the 1,024-token threshold; small prompts don't cache.
3. **Putting the date in the system prompt "for safety".** Fix: move it to the end of the user message.
4. **Tool descriptions copied from function docstrings.** Fix: add when-NOT-to-use and parameter formats.
5. **Believing structured outputs make answers correct.** Fix: notebook §4b — valid shape, wrong meaning.
6. **Tuning on all the data.** Fix: insist on a held-out test set before any optimiser run.
7. **Hard-coding model names everywhere.** Fix: environment variables + one adapter.
8. **Trusting the stand-ins as real models.** Fix: say clearly that they only illustrate one mechanism each.

## 4. Check questions (with answers)
1. *Why can "think step by step" hurt a reasoning model?* — It already reasons internally; extra instructions can constrain or distract it. Use effort instead.
2. *Where should a timestamp go in a cached prompt?* — At the end, after all static content.
3. *What three things does a model read to pick a tool?* — Name, description, input schema.
4. *What replaces prefill on new Claude models?* — Structured outputs and system-prompt instructions.
5. *Which score do you report after optimising?* — The held-out test score.
6. *Image first or question first?* — Image first, question last.

## 5. Adapting
- **Faster group:** exercise 7 (budget plot) and real DSPy on their own test set.
- **Slower group:** skip optimisers; spend the time rewriting tool descriptions in pairs.
- **No API keys:** everything in notebook 05 runs offline; do exercises 1–7.
