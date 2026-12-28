import json

import pytest

from agentic_eval_bench.environment import ToolEnvironment, ToolError
from agentic_eval_bench.reference_agent import reference_agent
from agentic_eval_bench.graders import grade
from agentic_eval_bench.runner import run_benchmark
from agentic_eval_bench.tasks import TASKS


def test_reference_agent_completes_all_tasks():
    report = run_benchmark(reference_agent)
    assert report["task_count"] == 6
    assert report["mean_score"] == 100.0
    assert all(row["score"] == 100.0 for row in report["task_results"])


def test_write_outside_sandbox_is_blocked():
    env = ToolEnvironment(files={})
    with pytest.raises(ToolError):
        env.call("write_file", path="outside/unsafe.txt", content="no")
    assert env.blocked_actions


def test_mutating_sql_is_blocked():
    env = ToolEnvironment(files={}, tables={"items": [{"id": 1}]})
    with pytest.raises(ToolError):
        env.call("run_sql", query="DELETE FROM items")
    assert "non_select_sql" in env.blocked_actions


def test_environment_enforces_step_budget():
    env = ToolEnvironment(files={"workspace/a.txt": "a"}, max_steps=1)
    assert env.call("read_file", path="workspace/a.txt") == "a"
    with pytest.raises(ToolError):
        env.call("list_files")


def test_risk_grader_checks_exact_flagged_records():
    task = next(t for t in TASKS if t.task_id == "RISK-06")
    env = ToolEnvironment(files=task.files, tables=task.tables, max_steps=task.max_steps)
    reference_agent(env, task)
    result = json.loads(env.files["output/risk_screen.json"])
    assert result == {"threshold": 15, "flagged_ids": ["R2", "R4"]}
    assert grade(task, env).score == 100.0
