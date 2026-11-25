"""Shift notes skill: local shift-note logging for healthcare workers.

Education only. These are personal productivity notes, not a legal medical
record, and never medical advice.
"""

from __future__ import annotations

from typing import Any

import mcp.types as types

from .store import JsonStore

SKILL_NAME = "shift-notes"

_SHIFT_NOTE_TOOL = types.Tool(
    name="log_shift_note",
    description="Log a personal shift note (date, shift, hours, free-text notes). Education only, not a medical record.",
    inputSchema={
        "type": "object",
        "properties": {
            "date": {"type": "string", "description": "Shift date (YYYY-MM-DD)"},
            "shift_type": {"type": "string", "description": "e.g. day, night, double"},
            "hours": {"type": "number", "description": "Hours worked"},
            "notes": {"type": "string", "description": "Personal shift notes (non-clinical)"},
            "nurse_name": {"type": "string", "description": "Your name or initials"},
        },
        "required": ["date", "notes"],
        "additionalProperties": False,
    },
)

_LIST_SHIFT_NOTES_TOOL = types.Tool(
    name="list_shift_notes",
    description="List all logged shift notes.",
    inputSchema={"type": "object", "properties": {}, "additionalProperties": False},
)


class ShiftNotesSkill:
    """Local shift-note record-keeping skill."""

    def __init__(self, store: JsonStore) -> None:
        self.store = store

    def list_tools(self) -> list[types.Tool]:
        return [_SHIFT_NOTE_TOOL, _LIST_SHIFT_NOTES_TOOL]

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> list[types.ContentBlock]:
        if name == "log_shift_note":
            return self._log_shift_note(arguments)
        if name == "list_shift_notes":
            return self._list_shift_notes()
        raise ValueError(f"Unknown tool: {name}")

    def _log_shift_note(self, arguments: dict[str, Any]) -> list[types.ContentBlock]:
        date = str(arguments.get("date", ""))
        notes = str(arguments.get("notes", ""))
        if not date or not notes:
            return [types.TextContent(type="text", text="date and notes are required.")]

        record = {
            "date": date,
            "shift_type": arguments.get("shift_type", ""),
            "hours": arguments.get("hours"),
            "notes": notes,
            "nurse_name": arguments.get("nurse_name", ""),
        }

        notes_list = self.store.get("shift_notes", [])
        notes_list.append(record)
        self.store.set("shift_notes", notes_list)

        return [
            types.TextContent(
                type="text",
                text=(
                    "Shift note logged (personal productivity record only, not a "
                    "medical record and not medical advice).\n"
                    f"Date: {date}\nShift: {record['shift_type']}\n"
                    f"Hours: {record['hours']}\nNotes: {notes}"
                ),
            )
        ]

    def _list_shift_notes(self) -> list[types.ContentBlock]:
        notes_list = self.store.get("shift_notes", [])
        if not notes_list:
            return [types.TextContent(type="text", text="No shift notes logged yet.")]
        lines = ["Shift notes (personal productivity records only):"]
        for idx, note in enumerate(notes_list, start=1):
            lines.append(
                f"{idx}. {note.get('date')} | {note.get('shift_type', '-')} | "
                f"{note.get('hours', '-')}h | {note.get('nurse_name', '-')}: {note.get('notes', '')}"
            )
        return [types.TextContent(type="text", text="\n".join(lines))]
