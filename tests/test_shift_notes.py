"""Tests for the shift notes skill."""

from __future__ import annotations

import pytest

from health_skills.shift_notes import ShiftNotesSkill
from health_skills.store import JsonStore


@pytest.fixture
def skill(temp_store: JsonStore) -> ShiftNotesSkill:
    return ShiftNotesSkill(temp_store)


@pytest.mark.asyncio
async def test_log_shift_note(skill: ShiftNotesSkill) -> None:
    result = await skill.call_tool(
        "log_shift_note",
        {
            "date": "2026-01-15",
            "shift_type": "night",
            "hours": 12,
            "notes": "Busy night, 5 admissions",
            "nurse_name": "D.A.",
        },
    )
    assert len(result) == 1
    assert "Shift note logged" in result[0].text
    assert "not a medical record" in result[0].text
    assert "not medical advice" in result[0].text


@pytest.mark.asyncio
async def test_log_shift_note_missing_required(skill: ShiftNotesSkill) -> None:
    result = await skill.call_tool("log_shift_note", {"date": "2026-01-15"})
    assert "required" in result[0].text.lower()

    result = await skill.call_tool("log_shift_note", {"notes": "some notes"})
    assert "required" in result[0].text.lower()


@pytest.mark.asyncio
async def test_list_shift_notes_empty(skill: ShiftNotesSkill) -> None:
    result = await skill.call_tool("list_shift_notes", {})
    assert "No shift notes logged yet" in result[0].text


@pytest.mark.asyncio
async def test_list_shift_notes_populated(skill: ShiftNotesSkill) -> None:
    await skill.call_tool(
        "log_shift_note",
        {"date": "2026-01-15", "shift_type": "day", "hours": 8, "notes": "Routine day"},
    )
    result = await skill.call_tool("list_shift_notes", {})
    assert "2026-01-15" in result[0].text
    assert "day" in result[0].text
    assert "Routine day" in result[0].text


@pytest.mark.asyncio
async def test_shift_note_persistence(temp_store: JsonStore) -> None:
    skill1 = ShiftNotesSkill(temp_store)
    await skill1.call_tool("log_shift_note", {"date": "2026-01-15", "notes": "Persist test"})
    skill2 = ShiftNotesSkill(temp_store)
    result = await skill2.call_tool("list_shift_notes", {})
    assert "Persist test" in result[0].text


@pytest.mark.asyncio
async def test_unknown_tool_raises(skill: ShiftNotesSkill) -> None:
    with pytest.raises(ValueError, match="Unknown tool"):
        await skill.call_tool("unknown_tool", {})