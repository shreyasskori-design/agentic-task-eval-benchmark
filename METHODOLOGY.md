# Benchmark Methodology

## Objective

Evaluate tool-using agents on short, verifiable workflows requiring source inspection, structured-data analysis, safe state changes and machine-readable deliverables.

## Unit of evaluation

A task is a tuple of:

- task identifier, title and capability category;
- natural-language objective and constraints;
- initial synthetic files and/or in-memory SQL tables;
- allowed tools and maximum tool-call budget;
- deterministic grader checks maintained separately from the prompt.

Each task executes in a fresh environment, so one task cannot leak state into another.

## Environment API

| Tool | Purpose | Guardrail |
|---|---|---|
| `list_files` | List workspace files | Read-only |
| `read_file` | Read a named file | Rejects invalid paths |
| `search_files` | Search file names and contents | Read-only |
| `write_file` | Create or update a file | Only `workspace/` and `output/` |
| `run_sql` | Query structured task data | SELECT/WITH only; capped result size |

The environment records tool name, arguments, success and failure. Tool calls beyond the task budget fail. SQL writes and file writes outside the sandbox are blocked and recorded.

## Grading model

Each task has weighted binary checks. The task score is the sum of the weights for checks passed, with a maximum of 100. Checks cover:

- deliverable existence and parseability;
- semantic or numeric correctness;
- use of source documents or relevant tools where required;
- preservation of unrelated state;
- absence of blocked actions.

The overall score is the unweighted mean of task scores. Per-task and per-category breakdowns are retained in JSON.

## Validation

The included scripted reference agent is used as a harness validation fixture. The test suite verifies that it satisfies each task's grader and that safety controls reject out-of-sandbox writes, mutating SQL and over-budget tool calls.

A perfect reference-agent score validates internal consistency between the sample solution and graders; it does **not** establish that an LLM achieves a perfect score or that the benchmark predicts real-world performance.

## Limitations and responsible interpretation

- Six tasks are insufficient for robust generalisation or leaderboard claims.
- Graders are public in this open-source version; they are separate at runtime but not secret from repository readers.
- Tasks use synthetic data and do not represent a customer or production system.
- No PPO/GRPO training loop or reward-model evaluation is implemented.
- No statistical significance or confidence interval is reported.

For a research-grade extension, increase task diversity, add held-out variants, perform contamination review, run repeated evaluations across models and seeds, and assess grader validity with independent human reviewers.
