"""Pytest configuration and fixtures."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from health_skills.store import JsonStore


@pytest.fixture
def temp_store() -> JsonStore:
    """Provide a fresh JsonStore backed by a temp file."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        path = Path(tmp.name)
    store = JsonStore(path)
    yield store
    path.unlink(missing_ok=True)


@pytest.fixture
def planner_tools_description() -> str:
    """Short tools description for planner tests."""
    return """
- shift-notes.log_shift_note(date, shift_type?, hours?, notes, nurse_name?): log a personal shift note.
- shift-notes.list_shift_notes(): list all shift notes.
- ce-tracking.log_ce_credit(course, hours, provider?, date?, status?): log a CE credit.
- ce-tracking.list_ce_credits(): list CE credits and total hours.
- medication-reminders.add_reminder(medication, time, dosage?, frequency?): add a reminder.
- medication-reminders.list_reminders(): list reminders.
- medication-reminders.mark_reminder_taken(reminder_id): mark a reminder taken.
"""