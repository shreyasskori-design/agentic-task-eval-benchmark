# Portfolio Case Study: Building a Deterministic Agent Evaluation Harness

## Project summary

I developed an independent, open-source starter benchmark to evaluate tool-using agents on constrained workflows. The goal was to make agent outcomes reproducible and inspectable instead of relying only on free-form response ratings.

## Problem

A model response can sound convincing while failing to use the right source, changing unrelated state, querying the wrong data, or returning an uncheckable deliverable. An evaluation harness should test task completion and tool behaviour, not just response fluency.

## What I designed and implemented

- A task schema with objective, constraints, initial workspace state, allowed tools and step budget.
- A sandboxed tool environment with file operations and read-only SQLite access.
- Six synthetic tasks covering policy-grounded retrieval, controlled configuration edits, SQL aggregation, support triage, incident-log analysis and quantitative risk screening.
- Separate deterministic graders with weighted checks and per-check diagnostics.
- Tool-call tracing and guardrails for path traversal, mutating SQL and excessive tool calls.
- A reference agent, reproducible JSON report and automated tests.

## Evaluation methodology

Each task starts with isolated data. The agent receives only the task prompt and tool interface. A separate grader checks the expected deliverable and selected behavioural constraints. Task scores range from 0 to 100 and the aggregate is the mean across the six tasks.

## Validation performed

The included reference agent completes all six tasks. The automated test suite checks reference-run consistency and verifies that the environment blocks out-of-sandbox writes, mutating SQL and tool calls beyond the step budget.

The reference score is a harness-validation result, not a model-performance result. The benchmark is intentionally labelled a starter suite and does not claim statistical validation or production-grade coverage.

## What I would improve next

1. Add larger, paraphrased task families and held-out variants.
2. Introduce model/API adapters and collect repeated runs, latency and cost.
3. Add human reviewer calibration and inter-rater agreement.
4. Evaluate resistance to shortcut strategies and reward/specification gaming.
5. Separate a private held-out grader set from the public starter tasks.

## Transparency

This is a new independent portfolio project built with AI assistance. It uses synthetic examples and is not derived from confidential employer or client material. It is not affiliated with any AI company or benchmark provider.
