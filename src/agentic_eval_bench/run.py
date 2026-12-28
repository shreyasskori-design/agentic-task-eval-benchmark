"""CLI: run the bundled deterministic reference agent."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .reference_agent import reference_agent
from .runner import run_benchmark


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Agentic Task Eval Bench")
    parser.add_argument("--output", default="results/reference_run.json", help="Output JSON path")
    args = parser.parse_args()
    report = run_benchmark(reference_agent)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Benchmark: {report['benchmark']} v{report['version']}")
    print(f"Tasks: {report['task_count']}")
    print(f"Mean score: {report['mean_score']:.2f}/100")
    for row in report["task_results"]:
        print(f"  {row['task_id']:<12} {row['score']:>6.1f}/100  ({row['steps_used']}/{row['step_budget']} steps)")
    print(f"Report written to: {output}")


if __name__ == "__main__":
    main()
