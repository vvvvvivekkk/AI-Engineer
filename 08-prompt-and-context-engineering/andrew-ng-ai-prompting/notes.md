# From AI novice to AI power user — prompting lessons from Andrew Ng

These notes are our own summary of Andrew Ng's lesson *"The AI novice and the AI power user"*, the opening video of his DeepLearning.AI course **AI Prompting for Everyone** (2026), plus a few ideas from his older course and newsletter. Links are in [resources.md](resources.md). We use his examples, but the wording is ours.

**Who this is for:** anyone who uses ChatGPT, Claude or Gemini in the chat window. No coding needed. It is the "everyday user" side of prompting; the main Module 08 lesson ([../concepts.md](../concepts.md)) is the "developer" side.

---

## 1. Key words first

- **Prompt** — the message you type to an AI model. It is your instruction.
- **LLM (large language model)** — the kind of AI behind ChatGPT, Claude and Gemini. It reads text and predicts good text to write back.
- **Context** — the background facts the AI needs for your task: files, notes, screenshots, who you are, what you want.
- **Thinking / reasoning mode** — a setting where the AI spends extra time (seconds to minutes) working through a problem before it answers.
- **Deep research** — a mode where the AI searches the web many times, reads many pages, and writes a report with sources.
- **Sycophancy** — the AI telling you what it thinks you want to hear, instead of the truth. (From an old word for a flatterer.)
- **Rubric** — a list of criteria used to judge something, like a teacher's marking scheme.
- **AI slop** — long, generic, bland AI text that says little.

---

## 2. The big idea: prompting changed

When ChatGPT came out in 2022, models were weak, so people learned to ask short, simple questions. In 2026 the models can read many documents, search the web, use tools and think for minutes. Many people still prompt them like a 2022 chatbot — or like a Google search box. Andrew calls those people **AI novices**. People who use the new abilities well are **AI power users**.

**Analogy:** a novice uses a smartphone only to make calls. A power user also uses maps, the camera, banking and translation. Same phone, very different value.

![Novice vs power user habits](images/novice_vs_power_user.png)

---

## 3. Habit 1 — Ask hard questions, and give the AI time to think

**Novice:** treats AI like a search engine. Example from the lesson: asking whether a fast-food chain still sells a certain taco. That is fine, but it uses a tiny part of the tool.

**Power user:** brings *hard* questions and lets the AI work on them.

Example: you are buying a car. You upload the spec sheets, the dealer quotes and the insurance plans, then ask:

> "Read all of these files. What are the trade-offs between these cars for me? Think hard before you answer."

The AI may think for many seconds or minutes, then write a detailed report. Andrew says this saves him a lot of time.

**Why it works:** modern models get better answers when they can reason step by step. Telling them to "read everything" and "think hard" (or switching on the thinking / deep-research mode) gives them that room.

---

## 4. Habit 2 — Give the right context

**Novice:** writes a short prompt and hopes the AI fills in the blanks.

> "Write a good self-review to send to my boss."

The AI does not know what you did this year, so it writes something generic.

**Power user:** thinks like a manager briefing a new employee.

**Analogy (Andrew's):** treat the AI like a very smart, very motivated fresh college graduate who knows nothing about *you* yet. Before you hand over a task, ask yourself: *"Would this person know enough to do a good job?"* Andrew calls this having a little **empathy for the AI** — without pretending it is a person.

So the power user attaches:
- a screenshot of the project tracker (what you worked on),
- recent project documents,
- a voice memo where you talk through your projects,

and *then* asks for the self-review. The result captures what you are actually proud of.

**Tip:** today's AI can take far more files and images than most people expect. When in doubt, add the context.

### A note on "lazy prompting"

In a 2025 newsletter, Andrew described a related idea he calls **lazy prompting**: for some tasks, send a quick, minimal prompt first and add detail only if the answer is poor. His example is pasting an error message into the AI with no extra words. This works when (a) the AI can guess what you want from what you pasted, and (b) you can check the answer quickly and try again. It is a bad idea when a wrong answer is expensive or slow to notice. He also notes that most people give *too little* context, not too much — so lazy prompting is an advanced move, not an excuse.

---

## 5. Habit 3 — Get honest feedback (avoid sycophancy)

Many AI systems were trained partly to make users happy. So if your question hints at the answer you want, the AI often agrees with you.

**Biased prompt (novice):**

> "I have a great business idea: mobile tie-dyeing. Critique it."

You called it *great* and said it is *yours*. The AI will likely praise it.

**Neutral prompt with a rubric (power user):**

> "Analyse this business idea objectively: mobile tie-dyeing.
> Score it out of 100 using only these criteria:
> 1. Is there a real problem?
> 2. Is there a market?
> 3. Do I have a competitive advantage?
> Explain the score for each criterion. Then ask me 3 questions that would help improve the idea."

Now the AI cannot tell whether you hope for praise or for a warning. In the lesson, the neutral version gave the idea a very low score and explained why — far more useful than flattery.

**Two tricks to remember:**
1. **Ask neutral questions.** Remove words like "great", "my", "I'm sure".
2. **Give a rubric.** Criteria force the AI to judge on evidence, not on your mood.

![Biased vs neutral prompt](images/sycophancy_flow.png)

---

## 6. Habit 4 — Write in stages, not in one shot

**Novice:** "Write a blog post about the BlackBerry." Result: long, generic AI slop.

**Power user:** uses AI as a **thinking partner** and builds the piece step by step:

1. Upload your own notes.
2. Ask for an **outline** based on your notes.
3. Give feedback: what you like, what to cut, what to add. Repeat a few rounds.
4. Ask to expand the outline into **bullet points**. Critique again.
5. Only then ask for the **final text**.

**Analogy:** an architect does not pour concrete first. Sketch → plan → blueprint → build. Fixing a sketch is cheap; fixing a building is not.

![Outline-first writing workflow](images/outline_first_writing.png)

---

## 7. Habit 5 — Know what AI is really good (and bad) at

AI makes mistakes, but fewer than many people think — especially with good prompts, and far fewer than in 2022–2023. Viral failures shaped public opinion, for example:

- counting the letter "r" in "strawberry" wrongly,
- answering "walk" to "I want to wash my car — should I walk or drive there?" (the car would stay at home).

These funny failures are not a fair picture of what AI can do. Power users use it for:
- deep research and written reports,
- analysing personal data (health, heart rate, running times),
- building websites and small apps.

**Lesson:** test AI on real work before you judge it. And to predict *when* to trust it, learn where its knowledge comes from (the next lesson in Andrew's course: pretrained knowledge vs web search).

---

## 8. Bonus — the two developer principles (ChatGPT Prompt Engineering for Developers)

Andrew's 2023 course with Isa Fulford (OpenAI) teaches two principles that still hold and match the habits above:

1. **Write clear and specific instructions.** Use delimiters (like `"""` or `<notes>` tags) to mark where your text starts and ends, ask for a structured output (a table, JSON), and say what to do if something is missing.
2. **Give the model time to think.** Ask it to work through the steps, or to work out its own answer before judging someone else's.

The main Module 08 lesson turns these into code (notebooks 01–02).

---

## 9. Before / after cheat sheet

| Situation | Novice prompt | Power-user prompt |
|---|---|---|
| Big decision | "Which car should I buy?" | Upload specs, quotes, insurance → "Read everything. Compare trade-offs for my needs: [needs]. Think hard before answering." |
| Writing about yourself | "Write my self-review." | Attach tracker screenshot + docs + voice memo → "Write a self-review for my boss from these. Lead with the 3 results I'm proudest of." |
| Feedback on an idea | "My great idea is X. Critique it." | "Evaluate idea X objectively. Score 0–100 on: problem, market, advantage. Justify each score." |
| Blog / essay | "Write a blog post about X." | Upload notes → "Outline a post from my notes." → feedback rounds → bullets → final draft |
| Quick fix | — | Lazy prompt is OK: paste the error, check the answer fast, add detail if needed |

---

## 10. Check yourself

1. Why does adding "my great idea" to a prompt make the feedback worse? *(It signals the answer you want; the AI tends to agree — sycophancy.)*
2. What question should you ask yourself before sending a prompt? *(Would a smart new graduate who doesn't know me have enough information to do this well?)*
3. Why outline first instead of asking for the final text? *(Cheap to fix early; you steer the content; avoids generic slop.)*
4. When is a lazy prompt a bad idea? *(When a wrong answer is costly or hard to spot quickly.)*
5. Name two tasks power users give AI that novices rarely do. *(Deep research reports; analysing personal data; building websites; multi-document comparisons.)*
