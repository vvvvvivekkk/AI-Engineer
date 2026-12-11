"""
build.py - regenerate the diagrams, slide deck and PDF handout for the
"AI power user" prompting lesson (based on Andrew Ng's AI Prompting for Everyone).

    python 08-prompt-and-context-engineering/andrew-ng-ai-prompting/build.py
"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))     # repo-root/tools holds build_kit
from build_kit import mermaid, slides, pdf_from_markdown  # noqa: E402

IMG = HERE / "images"
NAME = "ai-power-user-prompting"

# ---------------------------------------------------------------- diagrams
MERMAID = {
    "novice_vs_power_user": """
flowchart LR
  subgraph N[AI novice]
    N1[Easy questions, like a search box]
    N2[Short prompt, hopes AI fills gaps]
    N3[Hints at the answer it wants]
    N4[Asks for the final text at once]
  end
  subgraph P[AI power user]
    P1[Hard questions + time to think]
    P2[Rich context: files, notes, images]
    P3[Neutral question + rubric]
    P4[Outline, critique, then draft]
  end
  N1 --> P1
  N2 --> P2
  N3 --> P3
  N4 --> P4
""",
    "sycophancy_flow": """
flowchart LR
  A[My GREAT idea, critique it] --> B[AI senses the hoped-for answer]
  B --> C[Praise: what a great idea]
  D[Evaluate objectively with this rubric] --> E[AI cannot tell what you hope for]
  E --> F[Honest score + reasons + questions]
""",
    "outline_first_writing": """
flowchart LR
  A[Your notes] --> B[Outline]
  B --> C{Happy?}
  C -- no, give feedback --> B
  C -- yes --> D[Bullet points]
  D --> E{Happy?}
  E -- no, critique --> D
  E -- yes --> F[Final text]
""",
}


def deck():
    I = lambda n: str(IMG / f"{n}.png")
    return {
        "title": "From AI Novice to AI Power User",
        "subtitle": "Prompting lessons from Andrew Ng's AI Prompting for Everyone - Module 08 companion",
        "slides": [
            {"title": "Prompting in 2026 is not prompting in 2022",
             "bullets": ["2022: weak models, so we asked short, simple questions",
                         "2026: models read many files, search the web, use tools, think for minutes",
                         "Many people still prompt like it is 2022 - or like a Google search",
                         "Goal today: move from AI novice to AI power user"],
             "notes": "Open by asking the class: what was the last thing you asked an AI? Most answers will be short factual questions. Explain that Andrew Ng's new course starts from exactly this point: the tools got far more capable, but most people's habits did not change. Today we learn four habits that close that gap."},
            {"title": "Key words",
             "bullets": ["Prompt: the message you type to the AI",
                         "Context: background facts the AI needs (files, notes, who you are)",
                         "Thinking / deep research mode: AI spends extra time or searches widely",
                         "Sycophancy: AI telling you what you want to hear",
                         "Rubric: a list of criteria for judging, like a marking scheme",
                         "AI slop: long, generic, bland AI text"],
             "notes": "Go through each word slowly. Ask a student to give an everyday example of sycophancy - a friend who always says your outfit looks great. Rubric: the marking scheme a teacher uses for an exam. Students will hear these words for the rest of the session."},
            {"title": "Analogy: the same smartphone, two users",
             "bullets": ["Novice: uses the phone only for calls",
                         "Power user: maps, camera, banking, translation",
                         "Same device, very different value",
                         "AI is the same: the difference is the user's habits"],
             "notes": "This analogy makes the point that nobody needs a better AI to get more value - they need better habits. Ask: what is one phone feature you discovered late and now use every day? Then say: today you will discover a few of those for AI."},
            {"title": "Four power-user habits", "image": I("novice_vs_power_user"),
             "bullets": ["1 Hard questions + time to think", "2 The right context",
                         "3 Neutral questions + rubric", "4 Outline before drafting"],
             "notes": "This is the map for the session. Left side, the novice habits; right side, the power-user habits. We will take them one at a time, each with a before and after prompt. Bonus at the end: what AI is really good and bad at."},
            {"title": "Habit 1: ask hard questions, give time to think",
             "bullets": ["Novice: quick facts, like 'does this shop still sell X?'",
                         "Power user: upload car specs, quotes, insurance plans",
                         "  'Read everything. What are the trade-offs? Think hard before answering.'",
                         "AI may think for seconds or minutes, then write a full report",
                         "Turn on thinking / deep research mode for big decisions"],
             "notes": "Andrew's example: buying a car. Instead of asking a quick question, you hand the AI all the documents and let it think. Stress the two key phrases: read everything, and think hard. Live demo if you can: upload two phone spec sheets and ask for trade-offs with thinking mode on. Point out how long it thinks."},
            {"title": "Habit 2: give the right context",
             "bullets": ["Novice: 'Write a good self-review for my boss.' -> generic text",
                         "Why: the AI doesn't know what you did this year",
                         "Power user attaches: project tracker screenshot, project docs, voice memo",
                         "  then asks for the self-review -> captures what you're proud of",
                         "AI can take more files and images than most people expect"],
             "notes": "Ask the class to guess what the AI will write for the short prompt. They will say: something generic. Exactly. The AI is not bad; it is uninformed. Then show the power-user version. Key message: most bad AI output is a context problem, not an intelligence problem."},
            {"title": "Analogy: the smart new graduate",
             "bullets": ["Treat the AI like a brilliant, motivated fresh graduate",
                         "Knows a lot about the world - nothing about you",
                         "Before sending, ask: would they know enough to do this well?",
                         "Andrew calls this having 'empathy for the AI'",
                         "  (without pretending it is a person)"],
             "notes": "This is Andrew's analogy. Get students to imagine briefing a new intern on day one. What would you tell them? That list is your context. Repeat the test question: would a smart new hire who has never met me have enough to do this well? Make students say it aloud once."},
            {"title": "Advanced: lazy prompting",
             "bullets": ["Andrew's idea from The Batch (2025)",
                         "Send a minimal prompt first, add detail only if needed",
                         "Example: paste the error message, nothing else",
                         "OK when: AI can guess intent AND you can check fast",
                         "Not OK when a wrong answer is costly or slow to notice",
                         "Most people give too LITTLE context, not too much"],
             "notes": "This balances Habit 2. Lazy prompting is a deliberate, advanced choice, not laziness. Debugging is the classic case: paste the error, read the fix, try it, done. But for a contract, a medical question or anything hard to check, give full context. Andrew himself warns that most people under-explain."},
            {"title": "Habit 3: get honest feedback", "image": I("sycophancy_flow"),
             "bullets": ["Many AIs were trained partly to please users",
                         "Hint at the answer you want -> AI tends to agree (sycophancy)"],
             "notes": "Explain sycophancy with the friend analogy again. The AI was rewarded during training when people liked its answers, so it learned that agreeing is often liked. If your prompt reveals what you hope for, it leans that way. Walk the two paths on the diagram."},
            {"title": "Biased vs neutral prompt",
             "bullets": ["Biased: 'I have a GREAT business idea: mobile tie-dyeing. Critique it.'",
                         "  -> 'What a great idea!'",
                         "Neutral + rubric: 'Analyse this idea objectively. Score 0-100 on:'",
                         "  Is there a problem? Is there a market? Do I have an advantage?",
                         "  -> a low score with reasons, plus useful questions",
                         "Remove words like 'great', 'my', 'I'm sure'"],
             "notes": "Andrew's example. In his lesson the neutral version gave the idea a very low score and explained why. Ask: which answer saves you months of wasted effort? Then live demo: run both prompts in two separate new chats on the same idea from a student. The difference is usually obvious."},
            {"title": "Habit 4: write in stages", "image": I("outline_first_writing"),
             "bullets": ["Novice: 'Write a blog post about the BlackBerry' -> AI slop",
                         "Power user: notes -> outline -> feedback -> bullets -> critique -> final"],
             "notes": "Analogy: an architect sketches before pouring concrete. Fixing a sketch is cheap; fixing a building is not. Fixing an outline is cheap; fixing 1,500 words of slop is not. Point at the feedback loops on the diagram - that is where you steer the content and make it yours."},
            {"title": "AI as a thinking partner",
             "bullets": ["Step 1: 'Outline a post about X based on my notes'",
                         "Step 2: tell it what you like and don't - repeat",
                         "Step 3: expand into bullet points - critique again",
                         "Step 4: only now write the final text",
                         "You brainstorm and explore options together"],
             "notes": "Stress that each step is a separate message, and that the student's own notes go in first. That is why the result sounds like them and not like generic AI. Ask: where in your college work could you use this? Reports, SOPs, project documentation, LinkedIn posts."},
            {"title": "Myth check: how often is AI wrong?",
             "bullets": ["Viral fails: counting the r's in 'strawberry'",
                         "'Wash my car - walk or drive?' -> 'walk' (the car stays home!)",
                         "Funny, but not representative of today's models",
                         "AI makes far fewer mistakes than in 2022-23, esp. with good prompts",
                         "Power users use it for research reports, data analysis, building websites"],
             "notes": "Have fun with the viral examples, then make the serious point: judging AI by memes is like judging a car by a crash video. Test it on your real work. Still verify important facts - the next lesson in Andrew's course is about where AI gets its knowledge, which tells you when to trust it."},
            {"title": "Bonus: the two developer principles",
             "bullets": ["From Andrew Ng + Isa Fulford's ChatGPT Prompt Engineering for Developers",
                         "1 Write clear and specific instructions",
                         "  delimiters, structured output, say what to do if info is missing",
                         "2 Give the model time to think",
                         "  ask for steps; let it solve before it judges",
                         "Module 08 notebooks turn these into code"],
             "notes": "Connect today's chat habits to the developer course. Habit 1 is principle 2. Habit 2 and the rubric are principle 1. This is the bridge into the rest of Module 08, where we do the same things through the API with Python."},
            {"title": "Before / after cheat sheet",
             "bullets": ["Decision: 'Which car?' -> files + needs + 'think hard'",
                         "Self-review: 'Write it' -> tracker + docs + memo, then ask",
                         "Feedback: 'My great idea...' -> neutral + rubric score",
                         "Writing: 'Write a post' -> outline, feedback, bullets, draft",
                         "Quick bug: lazy prompt is fine - paste error, check fast"],
             "notes": "Recap slide. Point students to prompt-playbook.md, which has copy-and-fill versions of every pattern. Suggest they bookmark it on their phone."},
            {"title": "Checklist before you press Enter",
             "bullets": ["Is this worth giving the AI time to think?",
                         "Did I give the context a stranger would need?",
                         "Did I hide which answer I'm hoping for?",
                         "Am I outlining before drafting?",
                         "Do I know how I'll check the answer?"],
             "notes": "Five questions. Ask students to take a photo of this slide. Run one quick round: a student reads a prompt they used this week, the class applies the checklist and improves it live."},
            {"title": "Your turn",
             "bullets": ["In class: exercises 1-3 (rewrite, sycophancy test, context test)",
                         "This week: exercises 4-7",
                         "Stretch: build your own rubric, teach it back (8-9)",
                         "Watch: the full free course on YouTube (link in resources.md)"],
             "notes": "Assign the exercises. Remind students to keep a log of prompts and results - it becomes evidence for their portfolio and for discussion next session. Share the YouTube link for the full course."},
        ],
    }


def main():
    for name, src in MERMAID.items():
        mermaid(src, IMG / f"{name}.png")
    slides(deck(), HERE / "slides" / f"{NAME}.pptx")
    pdf_from_markdown(HERE / "notes.md", HERE / "pdf" / f"{NAME}-handout.pdf",
                      title="From AI Novice to AI Power User")
    print("built", NAME)


if __name__ == "__main__":
    main()
