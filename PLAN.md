# AI Engineering Learning Plan

The full plan behind this repo: every module's topics, materials, exercises, project and checkpoint.
For current progress, see the [README](README.md).

**Goal:** go from strong data engineer to production-grade AI engineer: someone who designs, builds,
evaluates and operates LLM-powered systems (RAG, agents, MCP integrations, fine-tuned models) and
can back every design decision with data.

**Format:** 11 modules + capstone, about 24 weeks at 10–12 h/week (about 260 h). Each module follows
the same loop:

1. **Learn:** core material (always free), plus optional "go deeper" links.
2. **Practice:** short exercises you can finish in one sitting.
3. **Build:** one Git project per module. Projects stack: later modules reuse and harden earlier
   ones, so by week 24 there are 3 portfolio-grade systems, not 11 toy demos.
4. **Checkpoint:** a concrete "you're done when…" test. Don't move on until you pass it.

**Why this order:** foundations → how LLMs work → calling them well → retrieval → *measuring
quality* → agents → protocols → customization → production → security. Evals sit in the middle on
purpose: from Module 5 onwards, every project ships with an eval suite.

## Ground rules

- **Build ≥ consume.** Aim for about 60% of the hours writing code.
- **Keep this repo public:** one folder per module or exercise, and a `LOG.md` with what was learned,
  what broke, and the numbers (latency, cost, accuracy).
- **Budget:** the content is free. Expect about $5–20/month in API credits. Use free tiers (Gemini
  API free tier, Hugging Face, Colab/Kaggle GPUs) and local models via Ollama to stay near zero.
- **Domain focus:** several projects use telecom alarm and root-cause-analysis (RCA) data on purpose.
  A domain portfolio ("AI for network operations") says more than another generic chatbot.

Legend: 🆓 free · 💲 paid/optional · ⭐ highest priority in the module · ✅ done in this repo

## Contents

| # | Module | Weeks | Project |
|---|---|---|---|
| 0 | [Engineering foundations](#module-0--engineering-foundations) | 1 | `ai-eng-journey` skeleton |
| 1 | [ML & deep learning fundamentals](#module-1--ml--deep-learning-fundamentals) | 2–3 | `alarm-burst-predictor` |
| 2 | [How LLMs work](#module-2--how-llms-work) | 4–5 | `mini-gpt` |
| 3 | [LLM APIs, prompt & context engineering, structured outputs](#module-3--llm-apis-prompt--context-engineering-structured-outputs) | 6–7 | `alarm-normalizer` |
| 4 | [Embeddings, vector search & RAG](#module-4--embeddings-vector-search--rag) | 8–10 | `golden-book-rag` |
| 5 | [Evaluation: making quality measurable](#module-5--evaluation-making-quality-measurable) | 11–12 | `evalkit` |
| 6 | [Agents, tool use & multi-agent systems](#module-6--agents-tool-use--multi-agent-systems) | 13–15 | `rca-agent` (portfolio #1) |
| 7 | [MCP & agentic coding](#module-7--mcp--agentic-coding) | 16–17 | `fmu-mcp-server` |
| 8 | [Fine-tuning & open models](#module-8--fine-tuning--open-models) | 18–19 | `alarm-slm` |
| 9 | [Production LLMOps](#module-9--production-llmops) | 20–21 | Production platform (portfolio #2) |
| 10 | [Security, guardrails & responsible AI](#module-10--security-guardrails--responsible-ai) | 22 | `SECURITY.md` + hardening |
| — | [Capstone & portfolio](#capstone--portfolio) | 23–24 | Polish the 3 portfolio systems |

Also: [week-by-week schedule](#week-by-week-schedule) · [master resource index](#master-resource-index)

---

## Module 0 — Engineering foundations

*Week 1 · about 10 h*

**What you'll learn:** the modern Python toolchain AI engineers use daily: typed Python, async I/O,
Pydantic models, FastAPI services, testing, Docker and Git workflows. Treat it as a self-assessment
and only fill the gaps.

**Self-assessment** (skip a topic if you can do it without looking anything up):

- Write an async function that calls 3 HTTP APIs concurrently, with timeouts and retries.
- Define nested Pydantic models with validators and export a JSON Schema.
- Expose a typed FastAPI endpoint with a streaming response, and run it in Docker.
- Write pytest tests with fixtures and mocks, and run them in GitHub Actions.
- Manage a project with `uv` (environment, lockfile, scripts).

**Core material**

- ⭐ 🆓 [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/): typed APIs, async, dependency injection.
- ⭐ 🆓 [Pydantic docs](https://docs.pydantic.dev/): the backbone of structured LLM outputs.
- 🆓 [The Missing Semester (MIT)](https://missing.csail.mit.edu/): shell, Git, debugging, tooling.
- 🆓 [Pro Git book](https://git-scm.com/book): branching, rebasing, PR workflow.
- 🆓 [Docker — Get started](https://docs.docker.com/get-started/)
- 🆓 [uv docs](https://docs.astral.sh/uv/) · [pytest docs](https://docs.pytest.org/)
- 🆓 [Python asyncio docs](https://docs.python.org/3/library/asyncio.html)

**Practice exercises**

1. ✅ Build a CLI that fetches 50 URLs concurrently with `httpx` + `asyncio.Semaphore` and measures
   latency p50/p95. → [`awesome-project/`](awesome-project/) · [tutorial](awesome-project/TUTORIAL.md)
2. ✅ Model alarm payloads as Pydantic classes and generate their JSON Schema. Done with the TM Forum
   TMF642 v5.0.1 standard payloads. → [`tmf-alarm-models/`](tmf-alarm-models/) · [tutorial](tmf-alarm-models/TUTORIAL.md)
3. Add a GitHub Actions workflow running `ruff`, `mypy` and `pytest` on every push.

**Git project — `ai-eng-journey` skeleton**

Create the repo that holds the whole journey: a `uv` workspace, a shared `common/` package (LLM
client wrapper placeholder, config via `pydantic-settings`, logging), pre-commit hooks, CI, a
Dockerfile template, and `LOG.md`.

**Checkpoint:** a fresh clone runs `uv sync && uv run pytest` green, and `docker compose up` serves a
hello-world FastAPI endpoint.

## Module 1 — ML & deep learning fundamentals

*Weeks 2–3 · about 22 h*

**What you'll learn:** enough maths and ML intuition to reason about models instead of treating them
as magic: vectors and matrices, gradients and backpropagation, loss functions, overfitting and
train/validation/test splits, classification metrics (precision/recall/F1, reused later in evals),
and how a neural network is trained in PyTorch.

**Core material**

- ⭐ 🆓 [Andrej Karpathy — Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html): lectures 1–3 (micrograd, makemore). The single best free resource for building intuition by coding.
- ⭐ 🆓 [3Blue1Brown — Neural networks series](https://www.3blue1brown.com/topics/neural-networks) and [Essence of linear algebra](https://www.3blue1brown.com/topics/linear-algebra)
- 🆓 [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course): a fast, practical ML refresher.
- 🆓 [PyTorch tutorials](https://pytorch.org/tutorials/): the "Learn the Basics" track.

**Go deeper (optional)**

- 🆓 [Andrew Ng — Machine Learning Specialization](https://www.coursera.org/specializations/machine-learning-introduction) (audit for free)
- 🆓 [fast.ai — Practical Deep Learning for Coders](https://course.fast.ai/)
- 🆓 [Dive into Deep Learning (d2l.ai)](https://d2l.ai/): an interactive textbook
- 🆓 [Mathematics for Machine Learning (book PDF)](https://mml-book.github.io/)
- 🆓 [Kaggle Learn](https://www.kaggle.com/learn): micro-courses with free notebooks

**Practice exercises**

1. Re-implement micrograd from memory after watching lecture 1; verify the gradients against PyTorch.
2. Compute precision, recall, F1 and a confusion matrix by hand for a 20-row example, then with scikit-learn.
3. Train a small MLP in PyTorch on a tabular dataset; plot training vs. validation loss and identify overfitting.

**Git project — `alarm-burst-predictor`**

Using historical alarm data (anonymised or synthetic), predict whether a cell site will enter an
alarm storm in the next N minutes. Start with a gradient-boosting baseline (scikit-learn/XGBoost),
then a PyTorch MLP. Report the metrics, the feature importance and a short "why this model" note.

**Checkpoint:** you can explain on a whiteboard what a gradient is, why we need a validation set,
and why your model's F1 beats the baseline.

## Module 2 — How LLMs work

*Weeks 4–5 · about 22 h*

**What you'll learn:** tokenization (BPE), embeddings, self-attention and the transformer block,
next-token prediction, sampling (temperature, top-p), context windows and the KV cache, the training
pipeline (pre-training → supervised fine-tuning → RLHF/RL from verifiable rewards), reasoning models,
and why models hallucinate. This is what lets you predict *how* a model will fail, the core skill of
an AI engineer.

**Core material**

- ⭐ 🆓 [Karpathy — Zero to Hero](https://karpathy.ai/zero-to-hero.html): "Let's build GPT: from scratch, in code, spelled out" and "Let's build the GPT Tokenizer". Also watch "Deep Dive into LLMs like ChatGPT" on [Karpathy's YouTube channel](https://www.youtube.com/@AndrejKarpathy).
- ⭐ 🆓 [Jay Alammar — The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/)
- 🆓 [Transformer Explainer (interactive)](https://poloclub.github.io/transformer-explainer/)
- 🆓 [Hugging Face LLM Course](https://huggingface.co/learn/llm-course): chapters 1–3 (transformers, tokenizers, the `transformers` library).

**Go deeper (optional)**

- 🆓 [Sebastian Raschka — LLMs-from-scratch (code repo)](https://github.com/rasbt/LLMs-from-scratch)
- 🆓 [Stanford CS336 — Language Modeling from Scratch](https://stanford-cs336.github.io/) (lectures + assignments)
- 🆓 [Stanford CS25 — Transformers United](https://web.stanford.edu/class/cs25/) (guest lectures from frontier labs)
- 🆓 [karpathy/nanoGPT](https://github.com/karpathy/nanoGPT) and [karpathy/nanochat](https://github.com/karpathy/nanochat): minimal end-to-end training code.

**Practice exercises**

1. Implement BPE: train a 1,000-token vocabulary on a Portuguese corpus and compare token counts with `tiktoken` on the same text. Note why non-English text costs more.
2. Implement scaled dot-product attention in NumPy; verify it against `torch.nn.functional.scaled_dot_product_attention`.
3. Sampling lab: with a small local model, generate the same prompt at temperature 0, 0.7 and 1.5, and with top-p 0.5/0.95. Document the behaviour.
4. Read one model card (e.g. an open-weights model on Hugging Face) and summarise it: parameters, context length, training data, licence, known limitations.

**Git project — `mini-gpt`**

Follow Karpathy's GPT lecture, then make it your own: train a character- or BPE-level GPT on a domain
corpus (vendor alarm descriptions or 3GPP spec excerpts). Add a config file, checkpointing, a
sampling CLI, a loss-curve plot, and a README explaining every part of the transformer block in your
own words.

**Checkpoint:** you can explain, without notes, why a model with a 200K context still "forgets"
facts in the middle, why temperature 0 isn't fully deterministic, and what RLHF changes about a base
model.

## Module 3 — LLM APIs, prompt & context engineering, structured outputs

*Weeks 6–7 · about 22 h*

**What you'll learn:** calling frontier and open models through APIs; message roles and system
prompts; prompt patterns (clear instructions, examples, XML tags, chain-of-thought, prefill);
*context engineering*: deciding exactly what goes into the context window, and in what order;
structured outputs with JSON Schema/Pydantic; tool/function-calling basics; streaming; token and cost
accounting; prompt caching; retries, rate limits and model fallbacks; running models locally.

**Core material**

- ⭐ 🆓 [Anthropic/Claude Academy](https://anthropic.skilljar.com/): free certificate courses; start with "Building with the Claude API". (Since August 2026 the catalogue is also branded Claude Academy, at academy.claude.com.)
- ⭐ 🆓 [Anthropic courses on GitHub](https://github.com/anthropics/courses): API fundamentals, an interactive prompt-engineering tutorial, tool use (Jupyter notebooks).
- ⭐ 🆓 [Claude prompt engineering guide](https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview)
- 🆓 [Anthropic — Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- 🆓 [OpenAI Cookbook](https://cookbook.openai.com/) and [OpenAI prompting guide](https://platform.openai.com/docs/guides/prompt-engineering)
- 🆓 [DeepLearning.AI — ChatGPT Prompt Engineering for Developers](https://www.deeplearning.ai/short-courses/chatgpt-prompt-engineering-for-developers/) (about 2 h)

**Tools to learn**

- 🆓 [Ollama](https://ollama.com/): run open models locally (zero API cost for practice).
- 🆓 [Gemini API docs](https://ai.google.dev/gemini-api/docs): a generous free tier.
- 🆓 [Instructor](https://python.useinstructor.com/) or [Pydantic AI](https://ai.pydantic.dev/): typed structured outputs.
- 🆓 [LiteLLM](https://docs.litellm.ai/): one interface over many providers; useful for fallbacks and cost tracking.
- 🆓 [Prompt Engineering Guide](https://www.promptingguide.ai/): a reference of techniques.

**Practice exercises**

1. Same task, three providers (one local via Ollama): compare quality, latency and cost per 1K requests in a table.
2. Prompt iteration log: take a deliberately bad prompt, improve it over 5 versions, and score each version on 20 fixed inputs. (This is a proto-eval; Module 5 formalises it.)
3. Force a model to return a nested Pydantic object; measure the schema-validation failure rate with and without the native structured-output mode.
4. Use prompt caching on a long system prompt; measure the difference in cost and latency.
5. Write a retry wrapper with exponential backoff, jitter, a timeout and fallback to a second model.

**Git project — `alarm-normalizer`**

A service that takes raw multi-vendor alarm payloads (JSON or text, in different schemas) and returns
a canonical, validated Pydantic object: vendor, managed object, severity, probable cause, specific
problem, a plain-English explanation and a suggested first action. Features: a FastAPI endpoint, a
streaming explanation mode, a provider-agnostic client, cost/latency logging per request, and a
fixture set of 50 realistic payloads. *Builds on [`tmf-alarm-models`](tmf-alarm-models/): the TMF642
`Alarm` model is a natural canonical target.*

**Checkpoint:** the normalizer returns schema-valid output for ≥98% of the 50 fixtures, and you can
show the cost per 1,000 alarms for two different models.

## Module 4 — Embeddings, vector search & RAG

*Weeks 8–10 · about 33 h*

**What you'll learn:** what embeddings are and how to choose an embedding model; similarity metrics;
vector indexes (HNSW, IVF) and vector databases; document parsing and chunking strategies; keyword
search (BM25) and *hybrid* search; reranking; query rewriting; metadata filtering; contextual
retrieval; citations and grounding; GraphRAG and agentic RAG at a conceptual level; and how to
measure retrieval quality (recall@k, MRR, nDCG).

**Core material**

- ⭐ 🆓 [DataTalks.Club — LLM Zoomcamp](https://github.com/DataTalksClub/llm-zoomcamp): a free 10-week hands-on course building an assistant over your own knowledge base; the 2026 curriculum covers agentic RAG, vector search, orchestration, evaluation and monitoring. Do modules 1–4 here; the rest supports Modules 5 and 9.
- ⭐ 🆓 [DeepLearning.AI — Retrieval Augmented Generation (Coursera, audit free)](https://www.coursera.org/learn/retrieval-augmented-generation-rag)
- ⭐ 🆓 [Anthropic — Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval): a practical technique with published numbers.
- 🆓 [Pinecone Learn](https://www.pinecone.io/learn/): excellent free articles on vector search, chunking, hybrid search and reranking.
- 🆓 [DeepLearning.AI — Building & Evaluating Advanced RAG](https://www.deeplearning.ai/short-courses/building-evaluating-advanced-rag/)

**Go deeper (optional)**

- 🆓 [Jason Liu — writing on systematically improving RAG](https://jxnl.co/writing/)
- 🆓 [Sentence Transformers docs](https://sbert.net/) and the [MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard) for choosing embedding models.
- 🆓 Vector stores: [pgvector](https://github.com/pgvector/pgvector) (Postgres), [Qdrant](https://qdrant.tech/documentation/), [Chroma](https://docs.trychroma.com/)
- 🆓 Frameworks (learn one, but build your first pipeline without them): [LlamaIndex docs](https://docs.llamaindex.ai/), [LangChain docs](https://docs.langchain.com/)

**Practice exercises**

1. Embed 1,000 sentences with two embedding models; visualise them with UMAP; inspect nearest neighbours that look wrong.
2. Chunking shoot-out: fixed-size vs. recursive vs. section/heading-aware on the same corpus. Measure recall@5 on 30 hand-written questions.
3. Add BM25 and combine it with vectors via reciprocal rank fusion; measure the gain on exact-identifier queries (alarm codes, part numbers: where pure vector search usually fails).
4. Add a cross-encoder reranker; measure the recall gain and the latency cost.
5. Make the model answer *only* from retrieved context, with inline citations; write 10 "unanswerable" questions and check that it refuses them.

**Git project — `golden-book-rag`**

A question-answering system over fault-management knowledge: vendor alarm dictionaries, runbooks,
3GPP/O-RAN spec excerpts and RCA write-ups (public specs and synthetic runbooks where real documents
can't be shared). Pipeline: parsing → heading-aware chunking → hybrid search in pgvector + BM25 →
reranking → grounded answer with citations → a small web UI (Streamlit or Gradio). Write the first
version from scratch (no framework), then re-implement retrieval in LlamaIndex or LangChain and
compare.

**Checkpoint:** on a 50-question gold set, retrieval recall@5 ≥ 0.85, every answer carries a valid
citation, and the system refuses ≥ 9 of 10 unanswerable questions.

## Module 5 — Evaluation: making quality measurable

*Weeks 11–12 · about 22 h*

**What you'll learn:** the skill that most separates AI engineers from people who build demos. Error
analysis on real traces (read outputs, label failure modes, count them); building gold datasets and
synthetic test data; code-based assertions vs. LLM-as-judge; validating a judge against human labels
(true-positive/true-negative rates); RAG-specific metrics (faithfulness, context precision/recall);
agent evals (tool-call correctness, trajectory, task success); online evals and production
monitoring; running evals in CI so a prompt change can't silently break things.

**Core material**

- ⭐ 🆓 [Hamel Husain & Shreya Shankar — free evals email course](https://ai.hamel.dev/eval-course): 17 lessons on the Analyze-Measure-Improve lifecycle and systematic error analysis, plus two free e-books (an evals FAQ and an advanced RAG optimisation & evals guide).
- ⭐ 🆓 [AI Evals for Everyone](https://ai-evals-course-website-2025.vercel.app): a free course with a video series and a certificate assessment.
- ⭐ 🆓 [Hamel Husain — Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/) and [the evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
- 🆓 [Galileo — Eval engineering for AI developers](https://github.com/rungalileo/eval-engineering): a free 5-part course with code on GitHub.
- 🆓 [Claude docs — Define success criteria and build evaluations](https://docs.claude.com/en/docs/test-and-evaluate/develop-tests)

**Tools (pick one framework and one tracer)**

- Frameworks: 🆓 [promptfoo](https://www.promptfoo.dev/) (YAML, great for CI), 🆓 [DeepEval](https://deepeval.com/) (pytest-style), 🆓 [Ragas](https://docs.ragas.io/) (RAG metrics), 🆓 [Inspect AI](https://inspect.aisi.org.uk/) (UK AISI; strong for agent evals).
- Tracing/observability (open source, self-hostable): 🆓 [Langfuse](https://langfuse.com/), 🆓 [Arize Phoenix](https://phoenix.arize.com/).
- 💲 Optional: Hamel & Shreya's paid cohort *AI Evals for Engineers & PMs* (Maven), for depth with feedback later.

**Practice exercises**

1. Error analysis: pull 100 outputs from `golden-book-rag`, label each pass/fail with a one-line reason, cluster the reasons into 5–8 failure modes, and rank them by frequency.
2. Write deterministic checks for every failure mode that code can catch (schema, citation present, no forbidden phrases, length).
3. Build an LLM judge for one subjective failure mode; hand-label 60 examples; report the judge's TPR/TNR; iterate on the judge prompt until both are > 0.85.
4. Generate 100 synthetic questions with deliberate variation dimensions (persona × intent × difficulty); deduplicate and spot-check them.
5. Add a GitHub Action that runs the eval suite on every PR and fails if the pass rate drops by more than 3 points.

**Git project — `evalkit`**

A reusable eval harness for all the projects: dataset versioning (JSONL in the repo), runners for
code checks and LLM judges, Langfuse/Phoenix tracing, an HTML/Markdown report (pass rates per failure
mode, cost, latency) and a CI gate. Retrofit it onto `alarm-normalizer` and `golden-book-rag`, and
publish the before/after numbers from one real improvement made through error analysis.

**Checkpoint:** you can show one chart where a change guided by error analysis moved a measured
failure mode, and a judge whose agreement with your labels you have quantified.

## Module 6 — Agents, tool use & multi-agent systems

*Weeks 13–15 · about 33 h*

**What you'll learn:** the spectrum from workflows (prompt chaining, routing, parallelisation,
orchestrator-workers, evaluator-optimizer) to autonomous agents; the agent loop (think → call tool →
observe); designing tools that models use well (names, descriptions, error messages, idempotency);
memory and state; planning and reflection; human-in-the-loop and approval gates; multi-agent patterns
and when they're worth the cost; frameworks (LangGraph, OpenAI Agents SDK, Claude Agent SDK,
smolagents); and debugging agents with traces.

**Core material**

- ⭐ 🆓 [Anthropic — Building effective agents](https://www.anthropic.com/engineering/building-effective-agents): read it twice; the workflow patterns are the vocabulary of the field.
- ⭐ 🆓 [Hugging Face AI Agents Course](https://huggingface.co/learn/agents-course): free, with certification; units cover fundamentals, smolagents, LlamaIndex and LangGraph, plus observability and evals.
- ⭐ 🆓 [LangChain Academy — Introduction to LangGraph](https://academy.langchain.com/): free; state graphs, persistence, human-in-the-loop.
- 🆓 [Anthropic — How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- 🆓 [Microsoft — AI Agents for Beginners](https://github.com/microsoft/ai-agents-for-beginners) (lessons + code)

**Go deeper (optional)**

- 🆓 [12-Factor Agents](https://github.com/humanlayer/12-factor-agents): principles for production-grade agents.
- 🆓 [Lilian Weng — LLM Powered Autonomous Agents](https://lilianweng.github.io/posts/2023-06-23-agent/): the classic conceptual overview.
- 🆓 SDK docs: [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/), and the Claude Agent SDK (see the Agent SDK section of [docs.claude.com](https://docs.claude.com/)).
- 🆓 [DeepLearning.AI short courses](https://www.deeplearning.ai/short-courses/): search for "agents", "LangGraph", "multi-agent".

**Practice exercises**

1. Build an agent loop from scratch in under 150 lines (no framework): a tool registry, JSON tool calls, a maximum step count, and error feedback to the model.
2. Implement each of the 5 workflow patterns from "Building effective agents" as a tiny script; note which you'd use for the RCA use case.
3. Tool design lab: give the agent a badly described tool and measure the misuse rate; rewrite the description and error messages; measure again.
4. Add a human approval step before any "write" tool (e.g. opening a ticket).
5. Write 20 agent eval cases with expected tool trajectories and run them through `evalkit`.

**Git project — `rca-agent` (portfolio project #1)**

An agent that triages an alarm storm. Given a burst of correlated alarms, it queries an alarm
database (SQL tool), looks up the topology (which sites share a transport link or a shared-RAN host),
retrieves runbooks via `golden-book-rag`, forms root-cause hypotheses, ranks them with evidence, and
drafts a ticket for human approval. Build it twice: first as a raw loop, then in LangGraph with
persisted state and checkpoints. Trace every run in Langfuse, and evaluate it on 30 replayed
historical incidents (synthetic if needed) where the true root cause is known.

**Checkpoint:** top-1 root-cause accuracy is reported on the incident set, the average steps and
cost per incident are known, and every failure is explained from its trace.

## Module 7 — MCP & agentic coding

*Weeks 16–17 · about 22 h*

**What you'll learn:** the Model Context Protocol, an open standard for connecting models to tools
and data: hosts, clients and servers; tools, resources and prompts; stdio vs. streamable HTTP
transports; authentication (OAuth); building, testing and securing MCP servers. Also agentic coding:
working effectively with coding agents (Claude Code and similar), writing agent skills, hooks and
subagents, and reviewing AI-written code with real engineering discipline.

**Core material**

- ⭐ 🆓 [Hugging Face MCP Course](https://huggingface.co/learn/mcp-course): a free course built with Anthropic, from beginner to building and deploying MCP apps; certification is also free.
- ⭐ 🆓 [Model Context Protocol docs & spec](https://modelcontextprotocol.io/)
- ⭐ 🆓 [Anthropic/Claude Academy](https://anthropic.skilljar.com/): "Introduction to Model Context Protocol", "MCP: Advanced Topics", "Claude Code in Action", "Introduction to Agent Skills".
- 🆓 [Microsoft — MCP for Beginners](https://github.com/microsoft/mcp-for-beginners): an open-source curriculum with examples in several languages.
- 🆓 [DataTalks.Club — AI Dev Tools Zoomcamp](https://github.com/DataTalksClub/ai-dev-tools-zoomcamp): a free course on AI-native software engineering: spec → backlog → build and deploy a full-stack app with AI assistance, then extend your coding agent with MCP, skills, hooks and subagents.
- 🆓 [Claude Code docs](https://docs.claude.com/en/docs/claude-code/overview) and [anthropics/skills](https://github.com/anthropics/skills) (example agent skills).

**Practice exercises**

1. Connect an existing MCP server (filesystem, Postgres, GitHub) to an MCP host and inspect the JSON-RPC traffic with the MCP Inspector.
2. Build a minimal MCP server in Python with one tool, one resource and one prompt (official SDK or FastMCP).
3. Add input validation, a read-only mode and structured errors; write tests for each tool.
4. Write a coding-agent skill that encodes a team convention (e.g. how to add a new vendor alarm mapping), and use it to implement a feature end to end. Review the diff as if a junior developer wrote it. *A first skill already exists here: [`tutorial-writer`](.claude/skills/tutorial-writer/).*

**Git project — `fmu-mcp-server`**

An MCP server exposing fault-management knowledge to any MCP-capable assistant: tools
`lookup_alarm(vendor, code)`, `search_runbooks(query)` (backed by `golden-book-rag`) and
`recent_alarms(site, window)` (read-only SQL), resources for alarm dictionaries, and a prompt
template for RCA. Support stdio and HTTP transports, token auth, rate limiting, audit logging and a
test suite. Then re-wire `rca-agent` to use these tools through MCP.

**Checkpoint:** the same server works from two different MCP hosts, its tests pass in CI, and its
README has a threat model for each tool.

## Module 8 — Fine-tuning & open models

*Weeks 18–19 · about 22 h*

**What you'll learn:** when fine-tuning beats prompting + RAG (and when it doesn't, which is usually);
dataset engineering (collecting, cleaning and formatting chat data; synthetic data and distillation
from a stronger model); supervised fine-tuning; parameter-efficient methods (LoRA, QLoRA); preference
tuning (DPO) at a conceptual level; quantization (GGUF, AWQ, 4/8-bit) and its accuracy trade-offs;
serving open models (llama.cpp, Ollama, vLLM); and choosing small models for latency- or
privacy-critical tasks.

**Core material**

- ⭐ 🆓 [Hugging Face LLM Course](https://huggingface.co/learn/llm-course): the fine-tuning chapters.
- ⭐ 🆓 [Unsloth docs & free notebooks](https://docs.unsloth.ai/): the fastest way to LoRA/QLoRA-tune on a free Colab or Kaggle GPU.
- ⭐ 🆓 [Maxime Labonne — LLM Course](https://github.com/mlabonne/llm-course): a roadmap and notebooks for fine-tuning, quantization and merging.
- 🆓 [Hugging Face smol course](https://github.com/huggingface/smol-course): practical alignment and fine-tuning of small models.
- 🆓 Library docs: [TRL](https://huggingface.co/docs/trl), [PEFT](https://huggingface.co/docs/peft)

**Go deeper (optional)**

- 🆓 [Raschka — LLMs-from-scratch](https://github.com/rasbt/LLMs-from-scratch): the chapters on classification and instruction fine-tuning.
- 🆓 Serving: [llama.cpp](https://github.com/ggml-org/llama.cpp), [vLLM docs](https://docs.vllm.ai/)
- Free compute: [Google Colab](https://colab.research.google.com/) and Kaggle notebooks (a free GPU quota each week).

**Practice exercises**

1. Build a 1,000-example instruction dataset from the alarm fixtures, using a strong model as the teacher; deduplicate it and hold out 15% for testing.
2. QLoRA-fine-tune a small open model (3–8B class) with Unsloth on Colab; track the loss; save the adapter.
3. Quantize the merged model to GGUF at two levels; serve it with Ollama; measure the accuracy drop and tokens/sec on a laptop.
4. Write a one-page decision memo: prompt-only vs. RAG vs. fine-tune vs. fine-tune + RAG for this task, covering accuracy, latency, cost per 1M requests and data-privacy implications.

**Git project — `alarm-slm`**

Fine-tune a small model to do the `alarm-normalizer` task on-premise (relevant for operators who
can't send network data to external APIs). Compare it head-to-head with the frontier-model version
using `evalkit`: schema validity, field accuracy, latency, $/1K alarms, and the hardware needed.
Publish the adapter on Hugging Face with a model card.

**Checkpoint:** a reproducible training script, a model card, and an eval table that justifies a
deploy/don't-deploy decision with numbers.

## Module 9 — Production LLMOps

*Weeks 20–21 · about 22 h*

**What you'll learn:** turning prototypes into services: the architecture of a generative-AI
platform (gateway, router, cache, guardrails, observability); latency engineering (streaming,
parallel calls, smaller models for sub-tasks, prompt caching); cost control (token budgets, caching,
batching, model routing); reliability (timeouts, retries, circuit breakers, fallbacks, idempotency);
tracing with the OpenTelemetry GenAI conventions; online evals and user feedback loops; versioning
prompts, datasets and models; deployment and CI/CD; load testing.

**Core material**

- ⭐ 🆓 [Chip Huyen — Building a Generative AI Platform](https://huyenchip.com/2024/07/25/genai-platform.html)
- ⭐ 🆓 [What We Learned from a Year of Building with LLMs](https://applied-llms.org/): tactical, operational and strategic lessons from practitioners.
- ⭐ 🆓 [Eugene Yan — Patterns for Building LLM-based Systems & Products](https://eugeneyan.com/writing/llm-patterns/)
- 🆓 [Full Stack Deep Learning — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) (recorded lectures; older, but the ops thinking holds up)
- 🆓 [DataTalks.Club — MLOps Zoomcamp](https://github.com/DataTalksClub/mlops-zoomcamp) (self-paced) and the LLM Zoomcamp's monitoring modules
- 🆓 [OpenTelemetry — GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) · [Langfuse docs](https://langfuse.com/docs)
- 🆓 [Claude docs — Prompt caching](https://docs.claude.com/en/docs/build-with-claude/prompt-caching)

**Go deeper (optional)**

- 🆓 [Made With ML](https://madewithml.com/): production ML engineering end to end.
- 🆓 [Decoding ML — LLM Twin course](https://github.com/decodingml/llm-twin-course): a full production LLM system with pipelines and deployment.
- 🆓 [Chip Huyen — aie-book resources](https://github.com/chiphuyen/aie-book): curated links by chapter (inference optimisation, architecture). 💲 The book *AI Engineering* (O'Reilly, 2025) itself is the best single paid purchase in this plan.

**Practice exercises**

1. Put a gateway in front of all the projects (LiteLLM proxy or your own): per-project keys, budgets, fallbacks, request logs.
2. Add semantic caching for repeated questions; measure the hit rate and the answer drift.
3. Load-test `golden-book-rag` with Locust or k6 at 5/20/50 concurrent users; find the bottleneck and fix one.
4. Build a dashboard: requests, p50/p95 latency, cost/day, eval pass rate, thumbs-up/down feedback.
5. Run a game day: kill the primary model provider and confirm the fallback is graceful.

**Git project — productionise `golden-book-rag` + `rca-agent` (portfolio project #2)**

Package both behind one FastAPI service with Docker Compose (API, Postgres/pgvector, Langfuse,
worker). CI/CD: lint → tests → `evalkit` gate → build → deploy to a free tier (Hugging Face Spaces,
Render, Fly.io or Modal). Add authentication, rate limiting, structured logs, OpenTelemetry traces,
prompt and dataset versioning, and an on-call runbook (`RUNBOOK.md`) written the way an operations
team would want it.

**Checkpoint:** a public URL, a green pipeline that blocks a deliberately bad prompt change, a
cost-per-request number, and a load-test report.

## Module 10 — Security, guardrails & responsible AI

*Week 22 · about 11 h*

**What you'll learn:** the LLM threat landscape: direct and indirect prompt injection, data
exfiltration through tools, the "lethal trifecta" (private data + untrusted content + an
exfiltration channel), insecure output handling, excessive agency, and supply-chain risks in models
and MCP servers. Defences: least-privilege tools, human approval, input/output filtering, sandboxing,
allow-lists, structured outputs. Also red-teaming; privacy and PII handling; and regulation,
especially the EU AI Act, which applies to most EU telecom operators.

**Core material**

- ⭐ 🆓 [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/)
- ⭐ 🆓 [Simon Willison — The lethal trifecta for AI agents](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) and his [prompt-injection archive](https://simonwillison.net/tags/prompt-injection/)
- ⭐ 🆓 [Lakera Gandalf](https://gandalf.lakera.ai/): a game that teaches prompt injection by doing it.
- 🆓 [EU AI Act explorer](https://artificialintelligenceact.eu/) and [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- 🆓 Guardrail tooling: [NVIDIA NeMo Guardrails](https://github.com/NVIDIA/NeMo-Guardrails); promptfoo's red-teaming mode (see [promptfoo](https://www.promptfoo.dev/)).

**Practice exercises**

1. Get as far as you can in Gandalf; write down every technique that worked.
2. Plant a malicious instruction inside a runbook document and see whether `rca-agent` follows it. Then fix it.
3. Run an automated red-team scan (promptfoo) against the deployed service; triage the findings.
4. Classify `rca-agent` under the EU AI Act risk categories and list the obligations that would follow.

**Git project — `SECURITY.md` + hardening PR**

Write a threat model for portfolio projects #1 and #2 (assets, trust boundaries, every tool's blast
radius), add an injection test suite to `evalkit`, and ship the defences: read-only credentials by
default, an approval gate on write tools, output sanitisation, PII redaction in logs, and an
allow-list for outbound URLs.

**Checkpoint:** the red-team suite runs in CI and the planted-injection test passes.

## Capstone & portfolio

*Weeks 23–24*

By now there are three portfolio pieces. Spend these two weeks polishing them, not starting new ones.

| # | Project | Proves you can… |
| --- | --- | --- |
| 1 | `rca-agent` (+ `fmu-mcp-server`) | design tools, build and evaluate an agent on a real domain problem, and expose capabilities via MCP |
| 2 | Production `golden-book-rag` platform | ship and operate an LLM service: retrieval quality, CI evals, tracing, cost, security |
| 3 | `alarm-slm` vs. frontier model study | make a model-selection decision with data (fine-tune vs. prompt vs. RAG) |

**Optional capstone ideas for a fourth piece**

- *Network AIOps copilot:* combine all three into one assistant for network operations engineers (chat + agent + a local-model fallback for sensitive data).
- *Open-source contribution:* fix an issue or add an integration in an eval, MCP or agent framework repo. Maintainers' code review is free mentorship.

**Portfolio checklist (every project)**

- A README with: the problem, an architecture diagram, how to run it in one command, an eval results table, the cost per request, and known limitations.
- A 2–3 minute demo video or GIF.
- `DECISIONS.md`: every significant choice and the numbers behind it ("chose hybrid search: +14 pts recall@5 on code-style queries").
- Tests + a CI badge; the eval report checked in.
- A short write-up (blog, LinkedIn or dev.to) per project.

## Week-by-week schedule

Assumes 10–12 h/week. Suggested rhythm: **Mon–Thu** 1.5 h learning, **Saturday** 4 h building,
**Sunday** 1 h updating `LOG.md` and writing. Faster track (20 h/week): about 13 weeks. Slower
(6 h/week): about 40 weeks. Keep the order, and stretch the weeks.

| Week | Module | Learn | Build / deliver |
| --- | --- | --- | --- |
| 1 | 0 Foundations | Self-assessment, fill the gaps | `ai-eng-journey` repo + CI |
| 2 | 1 ML/DL | Karpathy L1–2, 3Blue1Brown | micrograd re-implementation |
| 3 | 1 ML/DL | Karpathy L3, ML Crash Course | `alarm-burst-predictor` |
| 4 | 2 LLMs | Illustrated Transformer, Let's build GPT | attention in NumPy, BPE |
| 5 | 2 LLMs | Tokenizer lecture, HF LLM Course ch. 1–3 | `mini-gpt` |
| 6 | 3 APIs & prompting | Claude Academy API course, prompt guide | provider comparison, retries |
| 7 | 3 APIs & prompting | Context engineering, structured outputs | `alarm-normalizer` |
| 8 | 4 RAG | LLM Zoomcamp mod. 1–2, Pinecone Learn | embeddings + chunking lab |
| 9 | 4 RAG | Hybrid search, reranking, contextual retrieval | `golden-book-rag` v1 |
| 10 | 4 RAG | Advanced RAG course, frameworks | `golden-book-rag` v2 + gold set |
| 11 | 5 Evals | Hamel/Shreya email course, AI Evals for Everyone | error analysis on 100 traces |
| 12 | 5 Evals | Evals FAQ, judge validation | `evalkit` + CI gate |
| 13 | 6 Agents | Building effective agents, HF Agents Course | raw agent loop |
| 14 | 6 Agents | LangGraph (LangChain Academy) | `rca-agent` v1 |
| 15 | 6 Agents | Multi-agent research system, 12-factor | `rca-agent` v2 + agent evals |
| 16 | 7 MCP | HF MCP Course, MCP spec | first MCP server |
| 17 | 7 MCP & agentic coding | Claude Academy MCP + Claude Code, AI Dev Tools Zoomcamp | `fmu-mcp-server` |
| 18 | 8 Fine-tuning | HF LLM Course FT chapters, Unsloth | dataset + QLoRA run |
| 19 | 8 Fine-tuning | Labonne LLM course, quantization | `alarm-slm` + decision memo |
| 20 | 9 LLMOps | GenAI platform, applied-llms.org | gateway, caching, dashboard |
| 21 | 9 LLMOps | FSDL, OTel GenAI | portfolio project #2 deployed |
| 22 | 10 Security | OWASP LLM Top 10, lethal trifecta, Gandalf | `SECURITY.md` + red-team suite |
| 23 | Capstone | — | polish READMEs, demos, write-ups |
| 24 | Capstone | — | final polish, portfolio walkthrough |

**Progress tracking:** after each checkpoint, tick it off in `LOG.md` with the numbers that proved it.
If a checkpoint takes more than 1.5× its planned time, stop and write down why before continuing.
That note usually reveals the gap.

## Master resource index

**Full free courses (the backbone)**

- [Karpathy — Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html)
- [Hugging Face Learn](https://huggingface.co/learn): LLM Course, Agents Course, MCP Course (free certificates)
- [Anthropic/Claude Academy](https://anthropic.skilljar.com/): API, MCP, Claude Code, Agent Skills (free certificates)
- [Anthropic courses (GitHub)](https://github.com/anthropics/courses)
- [DataTalks.Club Zoomcamps](https://datatalks.club/docs/courses/): LLM, MLOps, AI Dev Tools
- [LangChain Academy](https://academy.langchain.com/)
- [DeepLearning.AI short courses](https://www.deeplearning.ai/short-courses/)
- [AI Evals for Everyone](https://ai-evals-course-website-2025.vercel.app) · [Hamel & Shreya free evals series](https://ai.hamel.dev/eval-course)
- [Maxime Labonne — LLM Course](https://github.com/mlabonne/llm-course)
- [Microsoft — AI Agents for Beginners](https://github.com/microsoft/ai-agents-for-beginners) · [MCP for Beginners](https://github.com/microsoft/mcp-for-beginners)

**Free roadmaps to cross-check against**

- [Louis-François Bouchard — start-ai-engineering](https://github.com/louisfb01/start-ai-engineering)
- [Chip Huyen — aie-book resources](https://github.com/chiphuyen/aie-book)
- [DataTalks.Club — AI Engineering Roadmap wiki](https://datatalks.club/podwiki/wiki/ai-engineering-roadmap/)

**Essential essays (read them all)**

- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) · [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) · [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)
- [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/) · [Patterns for LLM systems](https://eugeneyan.com/writing/llm-patterns/) · [Applied LLMs](https://applied-llms.org/)
- [Building a GenAI Platform](https://huyenchip.com/2024/07/25/genai-platform.html) · [The lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) · [OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/)

**Paid, optional, worth it later**

- 💲 Chip Huyen, *AI Engineering* (O'Reilly, 2025): the reference book for this field.
- 💲 Hamel Husain & Shreya Shankar, *AI Evals for Engineers & PMs* (Maven cohort).

---

*Plan compiled in November 2026. The main courses (Hugging Face, Claude Academy, LLM Zoomcamp, the
evals courses) were confirmed current at that time; free tiers and URLs change. If a link moves, the
provider's main learning page above will have the current version.*
