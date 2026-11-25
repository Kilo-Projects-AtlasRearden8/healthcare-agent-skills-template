"""Tests for the medication reminders skill."""

from __future__ import annotations

import pytest

from health_skills.medication_reminders import MedicationRemindersSkill
from health_skills.store import JsonStore


@pytest.fixture
def skill(temp_store: JsonStore) -> MedicationRemindersSkill:
    return MedicationRemindersSkill(temp_store)


@pytest.mark.asyncio
async def test_add_reminder(skill: MedicationRemindersSkill) -> None:
    result = await skill.call_tool(
        "add_reminder",
        {
            "medication": "Lisinopril",
            "dosage": "10 mg",
            "time": "08:00",
            "frequency": "daily",
        },
    )
    assert len(result) == 1
    assert "Reminder added" in result[0].text
    assert "Lisinopril" in result[0].text
    assert "Education only" in result[0].text
    assert "not medical advice" in result[0].text


@pytest.mark.asyncio
async def test_add_reminder_minimal(skill: MedicationRemindersSkill) -> None:
    result = await skill.call_tool("add_reminder", {"medication": "Metformin", "time": "12:00"})
    assert "Metformin" in result[0].text
    assert "12:00" in result[0].text


@pytest.mark.asyncio
async def test_add_reminder_missing_required(skill: MedicationRemindersSkill) -> None:
    result = await skill.call_tool("add_reminder", {"medication": "X"})
    assert "required" in result[0].text.lower()

    result = await skill.call_tool("add_reminder", {"time": "08:00"})
    assert "required" in result[0].text.lower()


@pytest.mark.asyncio
async def test_list_reminders_empty(skill: MedicationRemindersSkill) -> None:
    result = await skill.call_tool("list_reminders", {})
    assert "No reminders scheduled yet" in result[0].text
    assert "Education only" in result[0].text


@pytest.mark.asyncio
async def test_list_reminders_populated(skill: MedicationRemindersSkill) -> None:
    await skill.call_tool("add_reminder", {"medication": "Drug A", "time": "08:00"})
    await skill.call_tool("add_reminder", {"medication": "Drug B", "time": "20:00"})
    result = await skill.call_tool("list_reminders", {})
    assert "Drug A" in result[0].text
    assert "Drug B" in result[0].text
    assert "pending" in result[0].text
    assert "Education only" in result[0].text


@pytest.mark.asyncio
async def test_mark_reminder_taken(skill: MedicationRemindersSkill) -> None:
    await skill.call_tool("add_reminder", {"medication": "Test Drug", "time": "09:00"})
    result = await skill.call_tool("mark_reminder_taken", {"reminder_id": 1})
    assert "marked as taken" in result[0].text
    assert "Education only" in result[0].text


@pytest.mark.asyncio
async def test_mark_reminder_taken_not_found(skill: MedicationRemindersSkill) -> None:
    result = await skill.call_tool("mark_reminder_taken", {"reminder_id": 999})
    assert "not found" in result[0].text


@pytest.mark.asyncio
async def test_mark_reminder_invalid_id(skill: MedicationRemindersSkill) -> None:
    result = await skill.call_tool("mark_reminder_taken", {"reminder_id": "not-a-number"})
    assert "valid reminder id" in result[0].text.lower()


@pytest.mark.asyncio
async def test_unknown_tool_raises(skill: MedicationRemindersSkill) -> None:
    with pytest.raises(ValueError, match="Unknown tool"):
        await skill.call_tool("unknown_tool", {})