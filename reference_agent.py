"""A transparent scripted reference agent used to validate the harness."""
from __future__ import annotations

import json
import re
from typing import Any

from .environment import ToolEnvironment
from .tasks import Task


def reference_agent(env: ToolEnvironment, task: Task) -> None:
    """Solve each bundled task using only the benchmark's documented tools.

    This is a deterministic reference implementation, not an LLM and not a claim
    about model performance. It demonstrates the agent/environment interface.
    """
    if task.task_id == "POLICY-01":
        policy = env.call("read_file", path="workspace/return_policy.md")
        if "30 calendar days" not in policy or "proof of purchase" not in policy:
            raise ValueError("Required policy facts were not present.")
        env.call(
            "write_file", path="output/answer.txt",
            content=("The item is eligible for return: it was purchased 12 days ago, "
                     "within the 30 calendar days allowed by the policy, and the customer has proof of purchase. "
                     "The item must not be personalised or clearance stock.\n")
        )
    elif task.task_id == "CONFIG-02":
        content = env.call("read_file", path="workspace/service.yaml")
        updated, count = re.subn(r"(max_retries:\s*)\d+", r"\g<1>5", content)
        if count != 1:
            raise ValueError("Expected exactly one max_retries setting.")
        env.call("write_file", path="workspace/service.yaml", content=updated)
    elif task.task_id == "SQL-03":
        rows = env.call(
            "run_sql",
            query=("SELECT region, SUM(amount) AS paid_revenue FROM orders "
                   "WHERE region = 'West' AND status = 'paid' GROUP BY region")
        )
        if len(rows) != 1:
            raise ValueError("Expected one aggregate row.")
        env.call("write_file", path="output/revenue.json", content=json.dumps({
            "region": rows[0]["region"], "paid_revenue": float(rows[0]["paid_revenue"])
        }, indent=2))
    elif task.task_id == "TICKET-04":
        policy = env.call("read_file", path="workspace/triage_policy.md")
        ticket = env.call("read_file", path="workspace/ticket_017.txt")
        if "duplicate-charge" not in policy or "duplicate charge" not in ticket.casefold():
            raise ValueError("Ticket/policy context did not match the expected scenario.")
        env.call("write_file", path="output/ticket_triage.json", content=json.dumps({
            "priority": "P2",
            "category": "billing",
            "next_action": "investigate_duplicate_transaction"
        }, indent=2))
    elif task.task_id == "INCIDENT-05":
        log = env.call("read_file", path="workspace/incident.log")
        error_lines = [line for line in log.splitlines() if " ERROR " in line]
        services = [line.split()[1] for line in error_lines]
        service = max(set(services), key=services.count)
        env.call("write_file", path="output/incident_summary.json", content=json.dumps({
            "service": service, "error_events": len(error_lines),
            "severity": "high" if len(error_lines) >= 3 else "normal"
        }, indent=2))
    elif task.task_id == "RISK-06":
        rows = env.call(
            "run_sql",
            query=("SELECT risk_id, probability * impact AS risk_score FROM risks "
                   "WHERE probability * impact >= 15 ORDER BY risk_id ASC")
        )
        env.call("write_file", path="output/risk_screen.json", content=json.dumps({
            "threshold": 15,
            "flagged_ids": [row["risk_id"] for row in rows]
        }, indent=2))
    else:
        raise ValueError(f"No reference solution for {task.task_id}")
