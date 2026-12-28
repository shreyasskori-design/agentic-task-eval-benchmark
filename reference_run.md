# Reference Harness Validation

**Benchmark:** Agentic Task Eval Bench v0.1.0  
**Run type:** Deterministic scripted reference agent (not an LLM)  
**Task count:** 6  
**Mean score:** 100.00 / 100

| Task | Score | Tool calls used | Budget |
|---|---:|---:|---:|
| POLICY-01 | 100 | 2 | 6 |
| CONFIG-02 | 100 | 2 | 5 |
| SQL-03 | 100 | 2 | 5 |
| TICKET-04 | 100 | 3 | 6 |
| INCIDENT-05 | 100 | 2 | 5 |
| RISK-06 | 100 | 2 | 5 |

This run confirms that the task fixtures, reference solutions and deterministic graders are internally consistent. It is **not** a model benchmark result, an external evaluation, or evidence that an LLM achieved this score.
