"""Medication reminders skill: personal reminder scheduling.

Education only. This is a personal productivity aid, never medical advice,
never a substitute for a clinician or pharmacist, and never a replacement for
prescribed medication instructions.
"""

from __future__ import annotations

from typing import Any

import mcp.types as types

from .store import JsonStore

SKILL_NAME = "medication-reminders"

_DISCLAIMER = (
    "\n\nEducation only: this reminder is a personal productivity aid, not "
    "medical advice. Follow your prescriber's and pharmacist's instructions."
)

_ADD_REMINDER_TOOL = types.Tool(
    name="add_reminder",
    description="Add a personal medication reminder. Education only, not medical advice.",
    inputSchema={
        "type": "object",
        "properties": {
            "medication": {"type": "string", "description": "Medication name"},
            "dosage": {"type": "string", "description": "Dosage (as prescribed)"},
            "time": {"type": "string", "description": "Time of day (HH:MM)"},
            "frequency": {"type": "string", "description": "e.g. daily, twice daily"},
        },
        "required": ["medication", "time"],
        "additionalProperties": False,
    },
)

_LIST_REMINDERS_TOOL = types.Tool(
    name="list_reminders",
    description="List all scheduled medication reminders.",
    inputSchema={"type": "object", "properties": {}, "additionalProperties": False},
)

_MARK_TAKEN_TOOL = types.Tool(
    name="mark_reminder_taken",
    description="Mark a medication reminder as taken.",
    inputSchema={
        "type": "object",
        "properties": {
            "reminder_id": {"type": "integer", "description": "Reminder number from list_reminders"}
        },
        "required": ["reminder_id"],
        "additionalProperties": False,
    },
)


class MedicationRemindersSkill:
    """Local medication reminder scheduler."""

    def __init__(self, store: JsonStore) -> None:
        self.store = store

    def list_tools(self) -> list[types.Tool]:
        return [_ADD_REMINDER_TOOL, _LIST_REMINDERS_TOOL, _MARK_TAKEN_TOOL]

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> list[types.ContentBlock]:
        if name == "add_reminder":
            return self._add_reminder(arguments)
        if name == "list_reminders":
            return self._list_reminders()
        if name == "mark_reminder_taken":
            return self._mark_taken(arguments)
        raise ValueError(f"Unknown tool: {name}")

    def _add_reminder(self, arguments: dict[str, Any]) -> list[types.ContentBlock]:
        medication = str(arguments.get("medication", ""))
        time = str(arguments.get("time", ""))
        if not medication or not time:
            return [types.TextContent(type="text", text="medication and time are required.")]

        reminder = {
            "medication": medication,
            "dosage": arguments.get("dosage", ""),
            "time": time,
            "frequency": arguments.get("frequency", "daily"),
            "taken": False,
        }

        reminders = self.store.get("medication_reminders", [])
        reminder["id"] = len(reminders) + 1
        reminders.append(reminder)
        self.store.set("medication_reminders", reminders)

        return [
            types.TextContent(
                type="text",
                text=(
                    "Reminder added.\n"
                    f"Medication: {medication}\nDosage: {reminder['dosage']}\n"
                    f"Time: {time}\nFrequency: {reminder['frequency']}"
                    + _DISCLAIMER
                ),
            )
        ]

    def _list_reminders(self) -> list[types.ContentBlock]:
        reminders = self.store.get("medication_reminders", [])
        if not reminders:
            return [
                types.TextContent(
                    type="text", text="No reminders scheduled yet." + _DISCLAIMER
                )
            ]
        lines = ["Medication reminders (personal aid only, not medical advice):"]
        for reminder in reminders:
            status = "taken" if reminder.get("taken") else "pending"
            lines.append(
                f"{reminder.get('id')}. {reminder.get('medication')} | "
                f"{reminder.get('time')} | {reminder.get('frequency', 'daily')} | {status}"
            )
        lines.append(_DISCLAIMER.strip())
        return [types.TextContent(type="text", text="\n".join(lines))]

    def _mark_taken(self, arguments: dict[str, Any]) -> list[types.ContentBlock]:
        reminder_id = arguments.get("reminder_id")
        try:
            reminder_id = int(reminder_id)
        except (TypeError, ValueError):
            return [types.TextContent(type="text", text="A valid reminder id is required.")]

        reminders = self.store.get("medication_reminders", [])
        for reminder in reminders:
            if reminder.get("id") == reminder_id:
                reminder["taken"] = True
                self.store.set("medication_reminders", reminders)
                return [
                    types.TextContent(
                        type="text",
                        text=(
                            f"Reminder {reminder_id} marked as taken."
                            + _DISCLAIMER
                        ),
                    )
                ]
        return [types.TextContent(type="text", text=f"Reminder {reminder_id} not found.")]
