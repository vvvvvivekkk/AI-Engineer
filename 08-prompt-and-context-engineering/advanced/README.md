# Module 08 Advanced — Prompt Engineering for Production (week 14, part 2)

**In one line:** what changes when a prompt runs thousands of times inside a product — reasoning models, caching, tool descriptions, guaranteed formats, automatic optimisation, images, and switching models.

## Goals — after this part you can
1. Prompt a reasoning model well and choose an **effort** level.
2. Order a prompt so **prompt caching** works, and estimate the saving.
3. Write **tool descriptions** that make the model pick the right tool.
4. Use **structured outputs**; explain why **prefill** is gone on new Claude models; use **stop sequences**.
5. Explain **automatic prompt optimisation** (DSPy: MIPROv2, GEPA) and the train/test rule.
6. Build **image-first** multimodal messages.
7. Build a **portability matrix** to test a prompt across models.

## Prerequisites
- Main Module 08 ([../concepts.md](../concepts.md) and notebooks 01–04).
- Helpful: the everyday-habits lesson in [../andrew-ng-ai-prompting/](../andrew-ng-ai-prompting/).

## Time estimate
| Part | Time |
|---|---|
| Read `concepts.md` | 60 min |
| Notebook 05 | 60–90 min |
| Exercises 1–7 (offline) | 3 h |
| Exercises 8–10 (with keys) | 2 h |
| **Total** | **about 7 h** |

## Which tool to use
- **Colab** — notebook 05 runs with no install and no key.
- **VS Code / local Jupyter** — if you have API keys in a `.env` file and want to run the real calls.

## File map
| Path | What it is |
|---|---|
| [concepts.md](concepts.md) | The lesson: 7 advanced topics, analogies, diagrams, mistakes, glossary |
| `notebooks/05-advanced-prompting.ipynb` | Offline experiments for all 7 topics; real calls run only with a key |
| `code/cache_cost_calculator.py` | Estimate caching savings for your own prompt sizes |
| `code/preflight.py` | Check a request for prefill, cache killers, short tool descriptions and more |
| [exercises.md](exercises.md) / [solutions/](solutions/solutions.md) | 10 exercises, easy → hard |
| [trainer-notes.md](trainer-notes.md) | 2-hour session plan, mistakes, check questions |
| [resources.md](resources.md) | Official docs for every topic |
| `slides/08-advanced-prompt-engineering.pptx` | 16-slide deck with speaker notes |
| `pdf/08-advanced-prompt-engineering-handout.pdf` | Printable concepts.md |
| `images/` | Diagrams (Mermaid source + PNG) |
| `build.py` | Regenerates images, notebook, slides and PDF |

## A note on the stand-ins
With no API key, the notebook uses small Python **stand-ins** (a word-overlap tool router, simulated model habits, a caching simulator). Each one illustrates a single mechanism honestly; none is a real LLM. With a key, the guarded cells call real models.
