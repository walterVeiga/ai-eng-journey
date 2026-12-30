---
name: tutorial-writer
description: Write a beginner-friendly, step-by-step TUTORIAL.md that teaches how a small project works, the way a senior training instructor would — plain words, analogies, ASCII diagrams, every CLI argument explained, annotated real output, and predict-run-compare lab exercises, with every command and number verified by actually running it. Use this whenever the user asks to explain code "so I can learn", wants a tutorial, walkthrough, lesson, guide, explainer or study notes for something just built, asks to "explain every step", or wants a learning write-up for a project in this repo — even if they don't say the word "tutorial".
---

# Tutorial writer

The reader is someone learning by building. They want to understand *why* the code works, be able to
reproduce every result themselves, and know how to read the output. A tutorial that sounds good but
has a command that fails or a number that doesn't match breaks that trust immediately, so accuracy
matters as much as clarity.

The reference example is `awesome-project/TUTORIAL.md` in this repo (concurrent URL fetching with
httpx + asyncio.Semaphore). Read it before writing your first tutorial with this skill — it shows the
tone, depth and structure this skill is aiming for. Start each new tutorial from `assets/template.md`.

## Workflow

### 1. Understand before you explain
- Read every file the tutorial will cover, and run the project yourself. You can't explain output
  you haven't seen.
- Write down the 4–6 things the reader should be able to *do* afterwards. These become the learning
  objectives and decide what goes in the concepts section — anything that doesn't serve one of them
  is a candidate to cut.

### 2. Make the results predictable
Learners learn most from predicting a result and then checking it. Real-world inputs (internet sites,
live APIs, random data) give different numbers every run, which makes predictions impossible to check.

- If the project has noisy inputs, offer (or build, with the user's agreement) a controlled one: a
  local fake server, a fixed seed, a fixed-delay option, a small sample file.
- Design 3–5 exercises where the answer can be worked out in advance: a simple formula, an extreme
  setting (1 vs max), a deliberately broken input, a too-short timeout.

### 3. Run everything and keep the real output
- Run every command the tutorial will show and paste the **actual** output. Never invent output or
  "round it to look nicer" — if a number is noisy, show the real one and say it will vary.
- Trigger the errors you plan to list in troubleshooting (server not running, bad argument, wrong
  directory, missing file) and copy their exact messages. Argument-parser messages, for instance,
  depend on argument order, so the guessed text is often wrong.
- Get line numbers from the file (`grep -n`), not from memory, and re-check them after any code edit.
- Do worked-example arithmetic twice, or check it with a one-liner the reader can also run.

Keep the outputs from these runs — the "our result" lines in the labs come from them.

### 4. Write in this order (see `assets/template.md`)
1. **Learning objectives** and a short "how this tutorial is organised" table.
2. **Setup** — exact commands, and what "it worked" looks like.
3. **Quick start** — run the thing once *before* any theory, so the reader sees the goal.
4. **Command-line reference** — every argument: default, plain meaning, example. Then 4–6
   copy-paste recipes. Explain each piece of non-obvious commands (e.g. `uvicorn module:app`).
5. **Concepts, step by step** — one step per idea, in the order the code uses them.
6. **Reading the output** — one real output, labelled ①②③, a table explaining each part with this
   run's actual values, a "you see… / it probably means…" interpretation table, and the traps.
7. **Labs** — predict → run → compare, with the formula, the command, the prediction, and our
   measured result.
8. **Troubleshooting** (symptom / cause / fix), **glossary**, **answers** to the check questions.

### 5. Verification pass before you finish
Re-read the finished file against this checklist:
- [ ] Every command was run; every output block is real.
- [ ] Every `file:line` reference matches the current code.
- [ ] Every error message in troubleshooting was actually triggered.
- [ ] Every worked example's arithmetic was checked.
- [ ] Every "check yourself" question has an answer at the end.
- [ ] No step depends on something the reader hasn't been told to do yet.

Then clean up after yourself: stop any servers you started and delete scratch files that aren't part
of the tutorial. Save the tutorial as `TUTORIAL.md` next to the code it explains, unless the user
asks for a different place.

## How to explain a concept

Each concept step follows the same rhythm, because a predictable shape makes it easy to follow:

1. **The problem** in one or two sentences — why this idea is needed at all.
2. **An everyday analogy** (a waiter, a bouncer, a phone line). Pick one that maps onto the real
   mechanism, not just the vibe, and reuse it consistently afterwards.
3. **An ASCII diagram** in a code block — a timeline, a queue, a before/after.
4. **The real code**, quoted from the file with its line range, followed by a short table or bullets
   explaining what each important line does.
5. **A key idea** callout (`> **Key idea:** …`) when there's a common misconception to head off.
6. Optionally a **✋ Check yourself** question that tests understanding, not recall.

For anything numeric (percentiles, rates, complexity), include a worked example small enough to do
by hand — about 10 values — and show each step of the arithmetic.

## Writing style

- Plain words and short sentences. Define every term the first time it appears, then use the same
  word every time — switching between synonyms makes beginners think they're different things.
- Prefer tables for reference material (arguments, symptoms, glossary) and prose for reasoning.
- Explain *why* a design choice was made, not only what it is (e.g. "the stopwatch starts after the
  semaphore so we measure the website, not our own queue").
- Call out traps explicitly with `> ⚠️ **Watch out:**` — the ways the output can mislead are among
  the most valuable things a senior instructor teaches.
- Be honest about limits: if a result varies between runs, or a tool can't do something, say so.
- Keep examples generic: no personal names, emails, account names or private paths in the tutorial.
