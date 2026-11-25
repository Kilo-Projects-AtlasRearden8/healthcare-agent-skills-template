"""Continuing education (CE) tracking skill.

Education only. Tracks CE credits for personal organization; it does not
verify licensure requirements or provide professional guidance.
"""

from __future__ import annotations

from typing import Any

import mcp.types as types

from .store import JsonStore

SKILL_NAME = "ce-tracking"

_LOG_CE_TOOL = types.Tool(
    name="log_ce_credit",
    description="Log a continuing education credit (course, provider, hours, date). Education only.",
    inputSchema={
        "type": "object",
        "properties": {
            "course": {"type": "string", "description": "Course or activity name"},
            "provider": {"type": "string", "description": "CE provider"},
            "hours": {"type": "number", "description": "Credit hours"},
            "date": {"type": "string", "description": "Completion date (YYYY-MM-DD)"},
            "status": {"type": "string", "description": "e.g. completed, in-progress"},
        },
        "required": ["course", "hours"],
        "additionalProperties": False,
    },
)

_LIST_CE_TOOL = types.Tool(
    name="list_ce_credits",
    description="List logged CE credits and show total hours.",
    inputSchema={"type": "object", "properties": {}, "additionalProperties": False},
)


class CETrackingSkill:
    """Local continuing-education credit tracker."""

    def __init__(self, store: JsonStore) -> None:
        self.store = store

    def list_tools(self) -> list[types.Tool]:
        return [_LOG_CE_TOOL, _LIST_CE_TOOL]

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> list[types.ContentBlock]:
        if name == "log_ce_credit":
            return self._log_ce_credit(arguments)
        if name == "list_ce_credits":
            return self._list_ce_credits()
        raise ValueError(f"Unknown tool: {name}")

    def _log_ce_credit(self, arguments: dict[str, Any]) -> list[types.ContentBlock]:
        course = str(arguments.get("course", ""))
        try:
            hours = float(arguments.get("hours", 0))
        except (TypeError, ValueError):
            hours = 0.0
        if not course or hours <= 0:
            return [types.TextContent(type="text", text="course and a positive hours value are required.")]

        record = {
            "course": course,
            "provider": arguments.get("provider", ""),
            "hours": hours,
            "date": arguments.get("date", ""),
            "status": arguments.get("status", "completed"),
        }

        credits = self.store.get("ce_credits", [])
        credits.append(record)
        self.store.set("ce_credits", credits)

        total = self._total_hours()
        return [
            types.TextContent(
                type="text",
                text=(
                    "CE credit logged (personal tracking only, not licensure "
                    "advice).\n"
                    f"Course: {course}\nProvider: {record['provider']}\n"
                    f"Hours: {hours}\nDate: {record['date']}\n"
                    f"Running total: {total} hours"
                ),
            )
        ]

    def _list_ce_credits(self) -> list[types.ContentBlock]:
        credits = self.store.get("ce_credits", [])
        if not credits:
            return [types.TextContent(type="text", text="No CE credits logged yet.")]
        total = self._total_hours()
        lines = [f"CE credits (personal tracking only). Total: {total} hours:"]
        for idx, credit in enumerate(credits, start=1):
            lines.append(
                f"{idx}. {credit.get('date', '-')} | {credit.get('course')} | "
                f"{credit.get('provider', '-')} | {credit.get('hours')}h | "
                f"{credit.get('status', '-')}"
            )
        return [types.TextContent(type="text", text="\n".join(lines))]

    def _total_hours(self) -> float:
        return float(
            sum(
                float(c.get("hours", 0) or 0)
                for c in self.store.get("ce_credits", [])
            )
        )
