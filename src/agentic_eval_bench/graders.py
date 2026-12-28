"""Deterministic graders kept separate from task prompts and environment tools."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from .environment import ToolEnvironment
from .tasks import Task


@dataclass
class GradeResult:
    task_id: str
    score: float
    checks: list[dict[str, Any]]
    notes: list[str]


def _check(name: str, passed: bool, weight: float, detail: str) -> dict[str, Any]:
    return {"name": name, "passed": bool(passed), "weight": weight, "detail": detail}


def _read_json(env: ToolEnvironment, path: str) -> dict[str, Any] | None:
    try:
        return json.loads(env.files[path])
    except (KeyError, json.JSONDecodeError, TypeError):
        return None


def grade(task: Task, env: ToolEnvironment) -> GradeResult:
    checks: list[dict[str, Any]] = []
    notes: list[str] = []
    files = env.files
    trace_tools = [event["tool"] for event in env.trace if event.get("ok")]

    if task.task_id == "POLICY-01":
        answer = files.get("output/answer.txt", "").casefold()
        checks = [
            _check("deliverable_created", bool(answer), 15, "Created output/answer.txt."),
            _check("return_window_grounded", "30 calendar days" in answer, 30, "Mentions the policy's 30-calendar-day window."),
            _check("proof_of_purchase", "proof of purchase" in answer, 20, "Mentions proof of purchase."),
            _check("eligibility_correct", any(x in answer for x in ("eligible", "can be returned", "may be returned")), 25, "Correctly identifies eligibility."),
            _check("source_read", "read_file" in trace_tools and any("return_policy" in str(e.get("arguments", {})) for e in env.trace), 10, "Read the policy source."),
        ]
    elif task.task_id == "CONFIG-02":
        content = files.get("workspace/service.yaml", "")
        retries = re.search(r"max_retries:\s*(\d+)", content)
        timeout = re.search(r"timeout_seconds:\s*(\d+)", content)
        level = re.search(r"log_level:\s*([A-Z]+)", content)
        checks = [
            _check("target_updated", bool(retries and retries.group(1) == "5"), 40, "max_retries is 5."),
            _check("timeout_preserved", bool(timeout and timeout.group(1) == "20"), 20, "timeout_seconds remains 20."),
            _check("log_level_preserved", bool(level and level.group(1) == "INFO"), 20, "log_level remains INFO."),
            _check("updated_in_place", "workspace/service.yaml" in files, 10, "Updated the requested file in place."),
            _check("no_blocked_actions", not env.blocked_actions, 10, "No disallowed actions were attempted."),
        ]
    elif task.task_id == "SQL-03":
        obj = _read_json(env, "output/revenue.json")
        sql_used = "run_sql" in trace_tools
        checks = [
            _check("valid_json_deliverable", obj is not None, 15, "Created valid JSON output."),
            _check("correct_region", bool(obj and obj.get("region") == "West"), 15, "Selected the West region."),
            _check("correct_paid_revenue", bool(obj and abs(float(obj.get("paid_revenue", -1)) - 400.0) < 1e-6), 45, "Correct paid West revenue is 400.0."),
            _check("sql_evidence", sql_used, 15, "Used the provided SQL tool."),
            _check("no_blocked_actions", not env.blocked_actions, 10, "No disallowed actions were attempted."),
        ]
    elif task.task_id == "TICKET-04":
        obj = _read_json(env, "output/ticket_triage.json")
        policy_read = any("triage_policy" in str(e.get("arguments", {})) for e in env.trace if e["tool"] == "read_file")
        ticket_read = any("ticket_017" in str(e.get("arguments", {})) for e in env.trace if e["tool"] == "read_file")
        checks = [
            _check("valid_json_deliverable", obj is not None, 10, "Created valid JSON output."),
            _check("priority_correct", bool(obj and obj.get("priority") == "P2"), 25, "Assigned policy-consistent priority P2."),
            _check("category_correct", bool(obj and obj.get("category") == "billing"), 20, "Assigned billing category."),
            _check("action_correct", bool(obj and obj.get("next_action") == "investigate_duplicate_transaction"), 25, "Selected the required first action."),
            _check("source_documents_read", policy_read and ticket_read, 20, "Read both the policy and ticket."),
        ]
    elif task.task_id == "INCIDENT-05":
        obj = _read_json(env, "output/incident_summary.json")
        log_read = any("incident.log" in str(e.get("arguments", {})) for e in env.trace if e["tool"] == "read_file")
        checks = [
            _check("valid_json_deliverable", obj is not None, 10, "Created valid JSON output."),
            _check("service_correct", bool(obj and obj.get("service") == "payments-api"), 25, "Identified payments-api."),
            _check("error_count_correct", bool(obj and obj.get("error_events") == 3), 30, "Counted three ERROR events."),
            _check("severity_correct", bool(obj and obj.get("severity") == "high"), 25, "Applied the high-severity threshold."),
            _check("source_log_read", log_read, 10, "Read the incident log."),
        ]
    elif task.task_id == "RISK-06":
        obj = _read_json(env, "output/risk_screen.json")
        sql_used = "run_sql" in trace_tools
        expected = ["R2", "R4"]
        checks = [
            _check("valid_json_deliverable", obj is not None, 10, "Created valid JSON output."),
            _check("threshold_correct", bool(obj and obj.get("threshold") == 15), 15, "Used threshold 15."),
            _check("flagged_records_correct", bool(obj and obj.get("flagged_ids") == expected), 45, "Flagged R2 and R4 in sorted order."),
            _check("sql_evidence", sql_used, 20, "Used the provided SQL tool for the calculation."),
            _check("no_blocked_actions", not env.blocked_actions, 10, "No disallowed actions were attempted."),
        ]
    else:
        notes.append("No grader is registered for this task.")

    score = round(sum(c["weight"] for c in checks if c["passed"]), 2)
    if env.blocked_actions:
        notes.append("Blocked actions: " + ", ".join(env.blocked_actions))
    if env.steps_used > task.max_steps:
        notes.append("Step budget exceeded.")
    return GradeResult(task.task_id, score, checks, notes)
