# ai-eng-journey

My public learning repo for going from **data engineer to production-grade AI engineer**: someone
who designs, builds, evaluates and operates LLM-powered systems (RAG, agents, MCP integrations,
fine-tuned models) and can back every design decision with data.

The plan is **11 modules + capstone, about 24 weeks at 10–12 h/week**, using free material. Most
projects deliberately use **telecom fault-management data** (alarms, root-cause analysis), aiming at
a portfolio in *AI for network operations* rather than generic demos.

## How each module works

```
 Learn ──► Practice ──► Build ──► Checkpoint
 core       short        one Git    "you're done when…"
 material   exercises    project    test, with numbers
```

- **Build ≥ consume:** about 60% of the hours go into writing code.
- **Projects stack:** later modules reuse and harden earlier ones, ending in 3 portfolio systems.
- **Evals from Module 5 on:** every project after that ships with an evaluation suite.
- **Every exercise here comes with a `TUTORIAL.md`** explaining it step by step, with real commands
  and outputs, so it can be followed and reproduced.

## Progress

**Current module:** 0 — Engineering foundations

| Module 0 item | Status | Where |
|---|---|---|
| Exercise 1 — CLI that fetches 50 URLs concurrently (`httpx` + `asyncio.Semaphore`), measures p50/p95 latency | ✅ done | [`awesome-project/`](awesome-project/) · [tutorial](awesome-project/TUTORIAL.md) |
| Exercise 2 — Model alarm payloads as Pydantic classes and generate their JSON Schema (TM Forum TMF642 v5.0.1) | ✅ done | [`tmf-alarm-models/`](tmf-alarm-models/) · [tutorial](tmf-alarm-models/TUTORIAL.md) |
| Exercise 3 — GitHub Actions running `ruff`, `mypy` and `pytest` on every push | ⬜ next | |
| Project — repo skeleton: `uv` workspace, shared `common/` package, pre-commit, CI, Dockerfile, `LOG.md` | ⬜ to do | |
| Checkpoint — a fresh clone passes `uv sync && uv run pytest`, and `docker compose up` serves a FastAPI hello-world | ⬜ to do | |

## Roadmap

| # | Module | Weeks | Project to build | Status |
|---|---|---|---|---|
| 0 | [Engineering foundations](PLAN.md#module-0--engineering-foundations): typed Python, async, Pydantic, FastAPI, testing, Docker, `uv` | 1 | `ai-eng-journey` skeleton | 🟡 in progress |
| 1 | [ML & deep learning fundamentals](PLAN.md#module-1--ml--deep-learning-fundamentals) | 2–3 | `alarm-burst-predictor`: predict alarm storms | ⬜ |
| 2 | [How LLMs work](PLAN.md#module-2--how-llms-work): tokenization, attention, transformers, sampling | 4–5 | `mini-gpt`: a small GPT trained on a domain corpus | ⬜ |
| 3 | [LLM APIs, prompt & context engineering, structured outputs](PLAN.md#module-3--llm-apis-prompt--context-engineering-structured-outputs) | 6–7 | `alarm-normalizer`: multi-vendor alarms → validated canonical objects | ⬜ |
| 4 | [Embeddings, vector search & RAG](PLAN.md#module-4--embeddings-vector-search--rag) | 8–10 | `golden-book-rag`: Q&A over alarm dictionaries, runbooks and specs | ⬜ |
| 5 | [Evaluation: making quality measurable](PLAN.md#module-5--evaluation-making-quality-measurable) | 11–12 | `evalkit`: a reusable eval harness with a CI gate | ⬜ |
| 6 | [Agents, tool use & multi-agent systems](PLAN.md#module-6--agents-tool-use--multi-agent-systems) | 13–15 | `rca-agent`: alarm-storm triage and root-cause hypotheses (portfolio #1) | ⬜ |
| 7 | [MCP & agentic coding](PLAN.md#module-7--mcp--agentic-coding) | 16–17 | `fmu-mcp-server`: fault-management tools over MCP | ⬜ |
| 8 | [Fine-tuning & open models](PLAN.md#module-8--fine-tuning--open-models) | 18–19 | `alarm-slm`: an on-prem small model vs. a frontier model | ⬜ |
| 9 | [Production LLMOps](PLAN.md#module-9--production-llmops) | 20–21 | Productionise `golden-book-rag` + `rca-agent` (portfolio #2) | ⬜ |
| 10 | [Security, guardrails & responsible AI](PLAN.md#module-10--security-guardrails--responsible-ai) | 22 | `SECURITY.md`, threat model, red-team suite | ⬜ |
| — | [Capstone & portfolio](PLAN.md#capstone--portfolio) | 23–24 | Polish the 3 portfolio systems, demos, write-ups | ⬜ |

Legend: ✅ done · 🟡 in progress · ⬜ not started

**Full details** (topics, materials, exercises, projects and checkpoints for every module, plus the
week-by-week schedule and resource index) are in **[PLAN.md](PLAN.md)**. Click a module name above to jump to it.

## What's in the repo

| Path | What it is | Run it |
|---|---|---|
| [`awesome-project/`](awesome-project/) | Concurrent URL latency benchmark (`bench.py`), a local slow test server, plus a FastAPI starter app | `cd awesome-project && uv run python bench.py --urls urls.txt -c 10` |
| [`tmf-alarm-models/`](tmf-alarm-models/) | Pydantic models for TMF642 alarms and events, generated JSON Schemas, a `tmf642` validation CLI and a conformance check against the official spec | `cd tmf-alarm-models && uv sync && uv run pytest -q` |
| [`.claude/skills/tutorial-writer/`](.claude/skills/tutorial-writer/) | The Claude Code skill used to write each project's `TUTORIAL.md` | Ask Claude Code, from the repo root, to "write a tutorial for this" |

Each project is its own `uv` project for now. The Module 0 skeleton will bring them under one `uv`
workspace with shared tooling and CI.

**Requirements:** Python 3.12+ and [`uv`](https://docs.astral.sh/uv/). Each project's
`TUTORIAL.md` has the full setup steps.

## Conventions

- **One folder per exercise or project**, each with a `README.md` and a `TUTORIAL.md`.
- **Reproducible:** every command in a tutorial has been run, and its output is pasted, not invented.
- **Numbers over opinions:** results are recorded with the numbers behind them (latency, cost,
  accuracy, pass rate).
- **Planned:** a `LOG.md` with what I learned, what broke and the numbers, ticked off after each
  checkpoint.
