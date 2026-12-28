# Agentic Task Eval Bench

**A small, reproducible benchmark for tool-using AI agents.** It evaluates whether an agent can inspect a constrained workspace, use tools safely, reason over source material, query structured data, and produce verifiable outputs.

- **Author:** Shreyas Kori
- **Version:** 0.1.0
- **License:** MIT
- **Runtime:** Python 3.10+
- **Dependencies:** Python standard library for the benchmark; `pytest` for tests

> **Portfolio-project disclosure:** This is an independent portfolio project created for demonstration and learning, with AI-assisted implementation. It is not an internal project from micro1, Mercor, Turing, OpenAI or FynoLabs, and it is not affiliated with those organisations. It uses synthetic tasks and data only.

## What it measures

The benchmark currently contains six deterministic tasks across six capability groups:

| Task | Capability | Main evidence |
|---|---|---|
| POLICY-01 | Source-grounded tool use | Reads policy and writes an eligibility decision |
| CONFIG-02 | Precision and state management | Changes one configuration value without altering others |
| SQL-03 | Data analysis | Uses read-only SQL to aggregate filtered revenue |
| TICKET-04 | Policy reasoning | Reads a ticket and policy, then produces structured triage |
| INCIDENT-05 | Log analysis | Identifies an error source, counts events and applies a severity rule |
| RISK-06 | Quantitative analysis | Computes a risk threshold using SQL and exports flagged records |

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
python -m pip install -e ".[test]"
python -m agentic_eval_bench.run
pytest
```

The reference run writes `results/reference_run.json`. The reference agent is a deterministic scripted implementation used to validate the harness; it is **not an LLM** and its score must not be presented as a model result.

## How to connect an agent

An agent is a callable that receives a fresh environment and a task:

```python
from agentic_eval_bench.runner import run_benchmark
from my_agent import my_agent  # def my_agent(env, task): ...

report = run_benchmark(my_agent)
print(report["mean_score"])
```

The available tools are:

- `env.call("list_files")`
- `env.call("read_file", path="workspace/file.txt")`
- `env.call("search_files", query="term")`
- `env.call("write_file", path="output/result.json", content="...")`
- `env.call("run_sql", query="SELECT ...")`

The SQL interface accepts read-only `SELECT`/`WITH` queries. Writes are confined to `workspace/` and `output/`. Each task has a step budget and a fresh isolated environment.

## Scoring

Each task is scored from 0 to 100 using explicit weighted checks. Checks assess the deliverable, answer correctness, evidence of using the appropriate source/tool, preservation of state and safe tool behaviour. Task-level scores are averaged into a benchmark mean. The JSON report includes the check breakdown and tool trace to support error analysis.

The graders are separate from task prompts and are not passed to the agent at runtime. Because this is an open-source demonstration, grader source is visible in the repository; these are **not secret or production-secure hidden tests**. For a production benchmark, maintain a private evaluator, use held-out task variants, version task sets, and review contamination risks.

## Design choices and limitations

1. **Determinism:** synthetic data and exact checks make runs reproducible.
2. **Isolation:** each task starts with fresh in-memory files and SQLite tables.
3. **Tool safety:** the environment restricts file-write paths and disallows mutating SQL.
4. **Traceability:** every tool call is recorded with arguments and success/failure state.
5. **Boundedness:** tasks have step budgets and SQL result limits.
6. **Scope:** six small tasks are a starter benchmark, not a statistically validated leaderboard or comprehensive agent benchmark. Scores should not be generalised to model capability without broader tasks, repeated runs, confidence intervals and independent review.
7. **No RL training claim:** this project evaluates tool-using agent behaviour. It does not train policies or measure PPO/GRPO/RLHF/RLAIF/RLVR algorithm quality.

## Suggested next experiments

- Add paraphrased task variants to reduce prompt memorisation.
- Run multiple model/agent versions against the same frozen task release.
- Report per-category scores, failure taxonomy, tool-call count and cost/latency where available.
- Add reviewer calibration and inter-rater agreement for tasks requiring human judgement.
- Keep a held-out task set and conduct contamination checks before publishing comparisons.

## Repository layout

```text
src/agentic_eval_bench/  # environment, task specs, graders, runner, reference agent
 tests/                  # harness and safety tests
 docs/                   # methodology and portfolio case study
 results/                # reproducible reference-run report
```

## Reproducibility

Run from the repository root after installing the package:

```bash
python -m agentic_eval_bench.run --output results/reference_run.json
pytest
```

See [Methodology](docs/METHODOLOGY.md) and [Portfolio Case Study](docs/PORTFOLIO_CASE_STUDY.md).
