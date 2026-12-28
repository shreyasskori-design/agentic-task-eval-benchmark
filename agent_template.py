"""Starter adapter for connecting an agent to Agentic Task Eval Bench."""
from __future__ import annotations

from agentic_eval_bench.environment import ToolEnvironment
from agentic_eval_bench.tasks import Task


def my_agent(env: ToolEnvironment, task: Task) -> None:
    """Implement your agent here using env.call(...).

    Example:
        available_files = env.call("list_files")
        source_text = env.call("read_file", path=available_files[0])
        env.call("write_file", path="output/answer.txt", content=source_text)

    Replace this template with your own agent logic. Respect each task's tool
    budget, allowed tools, file sandbox and task instructions.
    """
    raise NotImplementedError("Connect your agent implementation here.")
