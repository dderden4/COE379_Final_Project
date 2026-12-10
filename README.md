# COE379_Final_Project: AI College Course Planner

COE 379L Group 5 (Dilynn Derden, Evan Kuo, Victoria Zhang, Nick Straub).

A student describes their semester in plain English. An LLM turns that into structured
preferences, retrieves relevant courses with embeddings, and picks class sections through a
tool call. A verifier then checks the schedule: the courses exist, prerequisites are met,
credit hours are in range, and no times overlap. Any violations are sent back to the LLM,
which revises the schedule up to a fixed number of times. A schedule is shown as
**verified** only when the verifier accepts it.

See `docs/ai_component.md` for how the AI component works, and `docs/requirements.md`,
`docs/test_scenarios.md` and `docs/evaluation_plan.md` for requirements and evaluation.

## Setup

Requires [Ollama](https://ollama.com), [uv](https://docs.astral.sh/uv/) and Lean's
version manager [elan](https://github.com/leanprover/elan) (`brew install elan-init`).

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
uv sync
cd formal_methods && MACOSX_DEPLOYMENT_TARGET=14.0 lake build && cd ..   # Victoria's Lean verifier
```

On macOS, set `MACOSX_DEPLOYMENT_TARGET`. Without it, Lean 4.19's bundled linker marks the
program as needing "macOS 99.0", and macOS 26 refuses to run it (`dyld: __DATA_CONST segment
missing SG_READ_ONLY flag`).

## Run

```bash
uv run streamlit run app.py          # the web UI
uv run pytest                        # unit tests (no Ollama needed)
uv run pytest -m ollama -s           # live end-to-end test against Ollama
uv run python eval/run_eval.py       # baseline vs. full system → results/eval_summary.md
```

Settings live in `planner/config.py`, and each can be overridden with a `PLANNER_*` env var
(e.g. `PLANNER_CHAT_MODEL=qwen3:14b`). The app uses the Lean verifier by default; set
`PLANNER_VERIFIER=python` to use the Python reference checker instead.

The app's sidebar has a **catalog picker**:
- **Practice catalog (10 courses):** `data/synthetic_catalog.json`, the default. All tests and the
  evaluation use it.
- **UT ECE Spring 2027 (Nick's scraper):** `parser/data/ut_catalog_spring2027.json`. These are real
  UT ECE course offerings parsed from the department PDF by `parser/build_catalog.py`: 67 courses,
  of which 54 are usable (13 have prerequisites the parser couldn't read), with 129 sections.
- **Nick's generated sample (20 courses).**

The catalog format is in `docs/catalog_format.md`. Outside the app, point `PLANNER_CATALOG` at a
file, e.g.
`PLANNER_CATALOG=data/nick_sample_catalog.json uv run streamlit run app.py`.
`data/nick_sample_catalog.json` is Nick's generated sample data (20 ECE/M courses, not real UT
listings), copied from his `nick-work` branch.

## Layout

```
planner/
  config.py     settings (model, Ollama URL, retry limit)
  models.py     Pydantic data models (Course, Section, StudentPreferences, PlanResult, ...)
  catalog.py    loads the trusted course catalog
  llm.py        the only code that calls the LLM (OpenAI SDK → Ollama)
  parse.py      step 1: free text → StudentPreferences
  retrieve.py   step 2: embedding search over course descriptions (RAG)
  agent.py      steps 3–5: select via tool call → verify → feedback, bounded
  verifier.py   Verifier interface, LeanVerifier (runs Victoria's Lean program), Python reference checker
  baseline.py   LLM-only baseline for the evaluation
data/synthetic_catalog.json   practice catalog from docs/concrete_test_inputs.md (the default)
data/nick_sample_catalog.json Nick's generated sample in the scraper format
formal_methods/   Victoria's Lean verifier (specification, proofs, executable)
parser/       Nick's scraper: UT course PDF → data/ut_catalog_spring2027.json
app.py        Streamlit UI
eval/         evaluation scenarios and script
results/      evaluation output
tests/        pytest suite (FakeLLM, no network)
```

## Use of AI

The AI/ML component (the files listed above under `planner/`, plus `app.py`, `eval/`,
`tests/`, `data/synthetic_catalog.json`, `pyproject.toml`, `docs/catalog_format.md` and this
README) was drafted with
**Claude Code (Claude Opus 5.5)**. It was used for the design discussion, the implementation
plan, drafting the code and tests, and drafting this README and `docs/ai_component.md`.
Evan Kuo made the design decisions (local Ollama, a fixed Python pipeline instead of a
free-form agent, section-level scheduling, Streamlit) and reviewed and ran the code.
Details are in `docs/ai_component.md`. 

The course catalog processing components (the files under parser/, including the PDF and text parsers, prerequisite mappings, normalization functions, data models, and catalog generation script) was developed with assistance from ChatGPT (GPT-6.2). It was used for design discussions, debugging extraction and formatting issues, and converting natural-language prerequisites into structured logical requirements. Nick made the implementation decisions, reviewed and ran the code, and addressed data quality issues throughout the development of the final UT ECE Spring 2027 course catalog.

The final report is not AI-written.
