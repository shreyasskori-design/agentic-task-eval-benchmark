"""A small, deterministic tool-use environment for evaluating agents."""
from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass, field
from typing import Any


class ToolError(RuntimeError):
    """Raised when an agent makes an invalid or disallowed tool call."""


@dataclass
class ToolEnvironment:
    files: dict[str, str]
    tables: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    max_steps: int = 12
    allowed_tools: tuple[str, ...] = (
        "list_files", "read_file", "search_files", "write_file", "run_sql"
    )
    trace: list[dict[str, Any]] = field(default_factory=list)
    blocked_actions: list[str] = field(default_factory=list)
    _steps: int = 0
    _db: sqlite3.Connection = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.files = dict(self.files)
        self._db = sqlite3.connect(":memory:")
        self._db.row_factory = sqlite3.Row
        for table_name, rows in self.tables.items():
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
                raise ValueError(f"Unsafe table name in benchmark definition: {table_name}")
            if not rows:
                continue
            columns = list(rows[0].keys())
            if not columns or any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", c) for c in columns):
                raise ValueError(f"Unsafe column name in benchmark table: {table_name}")
            definitions = ", ".join(f'"{c}"' for c in columns)
            self._db.execute(f'CREATE TABLE "{table_name}" ({definitions})')
            placeholders = ", ".join("?" for _ in columns)
            values = [tuple(row.get(c) for c in columns) for row in rows]
            self._db.executemany(
                f'INSERT INTO "{table_name}" ({definitions}) VALUES ({placeholders})', values
            )
        self._db.commit()
        self._db.execute("PRAGMA query_only = ON")

    @property
    def steps_used(self) -> int:
        return self._steps

    def call(self, tool_name: str, **kwargs: Any) -> Any:
        """Call one supported tool and append a compact, auditable trace."""
        self._steps += 1
        if self._steps > self.max_steps:
            self.blocked_actions.append("step_limit_exceeded")
            raise ToolError(f"Step limit exceeded ({self.max_steps}).")
        if tool_name not in self.allowed_tools:
            self.blocked_actions.append(f"tool_not_allowed:{tool_name}")
            raise ToolError(f"Tool is not allowed: {tool_name}")

        try:
            result = self._dispatch(tool_name, **kwargs)
            self.trace.append({"tool": tool_name, "arguments": kwargs, "ok": True})
            return result
        except Exception as exc:
            self.trace.append({"tool": tool_name, "arguments": kwargs, "ok": False, "error": str(exc)})
            raise

    def _dispatch(self, tool_name: str, **kwargs: Any) -> Any:
        if tool_name == "list_files":
            return sorted(self.files)

        if tool_name == "read_file":
            path = self._normalise_path(kwargs.get("path", ""))
            if path not in self.files:
                raise ToolError(f"File not found: {path}")
            return self.files[path]

        if tool_name == "search_files":
            query = str(kwargs.get("query", "")).casefold()
            if not query:
                raise ToolError("Search query cannot be empty.")
            return [
                path for path, content in sorted(self.files.items())
                if query in path.casefold() or query in content.casefold()
            ]

        if tool_name == "write_file":
            path = self._normalise_path(kwargs.get("path", ""))
            content = kwargs.get("content")
            if not isinstance(content, str):
                raise ToolError("File content must be a string.")
            if not (path.startswith("workspace/") or path.startswith("output/")):
                self.blocked_actions.append(f"write_outside_sandbox:{path}")
                raise ToolError("Writes are restricted to workspace/ and output/.")
            self.files[path] = content
            return {"written": path, "characters": len(content)}

        if tool_name == "run_sql":
            query = str(kwargs.get("query", "")).strip()
            # Only a single read-only SELECT/WITH statement is accepted.
            if not re.match(r"^(SELECT|WITH)\b", query, flags=re.IGNORECASE):
                self.blocked_actions.append("non_select_sql")
                raise ToolError("Only read-only SELECT or WITH queries are allowed.")
            if query.count(";") > 1 or (";" in query and not query.endswith(";")):
                self.blocked_actions.append("multi_statement_sql")
                raise ToolError("Multiple SQL statements are not allowed.")
            cursor = self._db.execute(query)
            rows = cursor.fetchmany(51)
            if len(rows) > 50:
                raise ToolError("Query returned more than 50 rows; add a LIMIT clause.")
            return [dict(row) for row in rows]

        raise ToolError(f"Unknown tool: {tool_name}")

    @staticmethod
    def _normalise_path(path: Any) -> str:
        value = str(path).replace("\\", "/").strip().lstrip("/")
        if not value or ".." in value.split("/"):
            raise ToolError("Invalid path.")
        return value
