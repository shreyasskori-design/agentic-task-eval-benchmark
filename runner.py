"""Benchmark runner and machine-readable reporting."""
from __future__ import annotations

from typing import Callable, Any

from .environment import ToolEnvironment
from .graders import grade
from .tasks import TASKS, Task

Agent = Callable[[ToolEnvironment, Task], Any]


def run_benchmark(agent: Agent, tasks: tuple[Task, ...] = TASKS) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    for task in tasks:
        env = ToolEnvironment(
            files=task.files,
            tables=task.tables,
            max_steps=task.max_steps,
        )
        error = None
        try:
            agent(env, task)
        except Exception as exc:  # Keep one task failure from aborting the full run.
            error = f"{type(exc).__name__}: {exc}"
        result = grade(task, env)
        results.append({
            "task_id": task.task_id,
            "title": task.title,
            "category": task.category,
            "score": result.score,
            "max_score": 100,
            "steps_used": env.steps_used,
            "step_budget": task.max_steps,
            "tool_trace": env.trace,
            "blocked_actions": env.blocked_actions,
            "checks": result.checks,
            "notes": result.notes,
            "agent_error": error,
        })
    total = round(sum(r["score"] for r in results) / len(results), 2) if results else 0.0
    category_scores: dict[str, list[float]] = {}
    for row in results:
        category_scores.setdefault(row["category"], []).append(row["score"])
    return {
        "benchmark": "Agentic Task Eval Bench",
        "version": "0.1.0",
        "task_count": len(results),
        "mean_score": total,
        "task_results": results,
        "category_scores": {
            category: round(sum(scores) / len(scores), 2)
            for category, scores in category_scores.items()
        },
        "interpretation": (
            "Scores are deterministic checks on this small synthetic benchmark. "
            "They are not a general measure of model intelligence or RL training quality."
        ),
    }
