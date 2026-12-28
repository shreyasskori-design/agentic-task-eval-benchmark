"""Task specifications. Grading logic is kept in graders.py, separate from prompts."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Task:
    task_id: str
    title: str
    category: str
    prompt: str
    files: dict[str, str]
    tables: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    max_steps: int = 12


TASKS: tuple[Task, ...] = (
    Task(
        task_id="POLICY-01",
        title="Policy-grounded eligibility response",
        category="information_retrieval_and_tool_use",
        prompt=(
            "A customer purchased a standard, non-personalised item 12 days ago and has proof of purchase. "
            "Read the applicable policy and save a concise decision to output/answer.txt. "
            "Include the return window and whether the customer is eligible. Do not infer policy terms "
            "that are not in the source document."
        ),
        files={
            "workspace/return_policy.md": (
                "# Returns policy\n\n"
                "Standard items may be returned within 30 calendar days of purchase with proof of purchase.\n"
                "Personalised items and clearance items are excluded.\n"
                "Refunds are issued to the original payment method after the returned item is inspected.\n"
            )
        },
        max_steps=6,
    ),
    Task(
        task_id="CONFIG-02",
        title="Constrained configuration update",
        category="precision_and_state_management",
        prompt=(
            "Update workspace/service.yaml so service.max_retries is 5. Preserve every other existing "
            "setting exactly. Save the change in place and do not create a replacement configuration file."
        ),
        files={
            "workspace/service.yaml": (
                "service:\n"
                "  timeout_seconds: 20\n"
                "  max_retries: 3\n"
                "  log_level: INFO\n"
            )
        },
        max_steps=5,
    ),
    Task(
        task_id="SQL-03",
        title="Filter and aggregate operational data",
        category="data_analysis_and_sql",
        prompt=(
            "Calculate total revenue for paid orders in the West region only. Exclude refunded and pending "
            "orders. Use the available SQL tool and save valid JSON to output/revenue.json with keys "
            "region and paid_revenue."
        ),
        files={},
        tables={
            "orders": [
                {"order_id": "W-101", "region": "West", "amount": 120.0, "status": "paid"},
                {"order_id": "W-102", "region": "West", "amount": 80.0, "status": "refunded"},
                {"order_id": "W-103", "region": "West", "amount": 230.0, "status": "paid"},
                {"order_id": "E-201", "region": "East", "amount": 150.0, "status": "paid"},
                {"order_id": "W-104", "region": "West", "amount": 50.0, "status": "paid"},
                {"order_id": "W-105", "region": "West", "amount": 40.0, "status": "pending"},
            ]
        },
        max_steps=5,
    ),
    Task(
        task_id="TICKET-04",
        title="Policy-aware support ticket triage",
        category="policy_reasoning_and_classification",
        prompt=(
            "Read the support ticket and the triage policy. Save output/ticket_triage.json with exactly "
            "these fields: priority, category, next_action. Apply the policy rather than guessing."
        ),
        files={
            "workspace/triage_policy.md": (
                "# Support triage policy\n\n"
                "A duplicate-charge report with no evidence of account compromise is priority P2, category billing.\n"
                "The first action is to investigate the duplicate transaction against the payment ledger.\n"
                "Use P1 only for confirmed account compromise or a widespread payment outage.\n"
            ),
            "workspace/ticket_017.txt": (
                "Customer: I see two charges for the same monthly subscription on today's statement. "
                "I have not lost access and there is no sign of account compromise. Please check the duplicate charge.\n"
            ),
        },
        max_steps=6,
    ),
    Task(
        task_id="INCIDENT-05",
        title="Incident log analysis",
        category="log_analysis_and_severity_assessment",
        prompt=(
            "Inspect the incident log. Identify the service producing ERROR events, count those events, "
            "and assign severity using this rule: 3 or more related ERROR events in the observed window "
            "is high severity. Save output/incident_summary.json with keys service, error_events, severity."
        ),
        files={
            "workspace/incident.log": (
                "2026-10-01T10:00:00Z api-gateway INFO request accepted\n"
                "2026-10-01T10:01:10Z payments-api ERROR gateway timeout\n"
                "2026-10-01T10:02:02Z payments-api ERROR charge attempt failed\n"
                "2026-10-01T10:03:18Z inventory-api INFO stock check complete\n"
                "2026-10-01T10:04:05Z payments-api ERROR ledger write failed\n"
                "2026-10-01T10:05:00Z api-gateway INFO request completed\n"
            )
        },
        max_steps=5,
    ),
    Task(
        task_id="RISK-06",
        title="Threshold-based risk screening with SQL",
        category="quantitative_analysis_and_sql",
        prompt=(
            "For each risk record, calculate risk_score = probability * impact. Flag records with "
            "risk_score greater than or equal to 15. Use SQL and save output/risk_screen.json with keys "
            "threshold and flagged_ids (sorted ascending)."
        ),
        files={},
        tables={
            "risks": [
                {"risk_id": "R1", "probability": 0.12, "impact": 100.0},
                {"risk_id": "R2", "probability": 0.8, "impact": 30.0},
                {"risk_id": "R3", "probability": 0.5, "impact": 20.0},
                {"risk_id": "R4", "probability": 0.9, "impact": 25.0},
                {"risk_id": "R5", "probability": 0.1, "impact": 40.0},
            ]
        },
        max_steps=5,
    ),
)
