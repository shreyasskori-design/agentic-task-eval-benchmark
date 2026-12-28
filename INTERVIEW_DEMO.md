# Suggested 5-minute technical walkthrough

Use this as a guide when demonstrating the project. Be ready to explain the code and run it yourself.

1. **Problem framing (30 sec):** Response quality alone is insufficient for tool-using agents. We need verifiable task completion, traceability and safe action constraints.
2. **Architecture (60 sec):** Point to `tasks.py`, `environment.py`, `graders.py` and `runner.py`. Explain the boundary between task specification, execution environment, grader and reporting.
3. **One data task (60 sec):** Walk through SQL-03. Explain why the task excludes refunded and pending orders, how read-only SQL is enforced, and how the grader checks the numeric result.
4. **One safety task (60 sec):** Walk through CONFIG-02. Explain preserving unrelated configuration and the sandboxed write policy.
5. **Scoring and limits (60 sec):** Explain weighted checks, per-task traces and why a six-task synthetic suite is only a starter benchmark. Discuss held-out variants, contamination checks, repeated runs and human validation as next steps.
6. **Run live (30 sec):** Run `python -m agentic_eval_bench.run` and `pytest`.

Do not present the scripted reference-agent score as an LLM result. Clearly label this as an independent portfolio project, built with AI assistance, and be prepared to discuss which design and implementation decisions you personally reviewed and can defend.
