"""Tests for the CE tracking skill."""

from __future__ import annotations

import pytest

from health_skills.ce_tracking import CETrackingSkill
from health_skills.store import JsonStore


@pytest.fixture
def skill(temp_store: JsonStore) -> CETrackingSkill:
    return CETrackingSkill(temp_store)


@pytest.mark.asyncio
async def test_log_ce_credit(skill: CETrackingSkill) -> None:
    result = await skill.call_tool(
        "log_ce_credit",
        {
            "course": "ACLS Renewal",
            "provider": "AHA",
            "hours": 4.5,
            "date": "2026-02-01",
            "status": "completed",
        },
    )
    assert len(result) == 1
    assert "CE credit logged" in result[0].text
    assert "ACLS Renewal" in result[0].text
    assert "not licensure advice" in result[0].text


@pytest.mark.asyncio
async def test_log_ce_credit_missing_required(skill: CETrackingSkill) -> None:
    result = await skill.call_tool("log_ce_credit", {"course": "Test"})
    assert "required" in result[0].text.lower()

    result = await skill.call_tool("log_ce_credit", {"hours": 2})
    assert "required" in result[0].text.lower()

    result = await skill.call_tool("log_ce_credit", {"course": "Test", "hours": 0})
    assert "positive" in result[0].text.lower()


@pytest.mark.asyncio
async def test_list_ce_credits_empty(skill: CETrackingSkill) -> None:
    result = await skill.call_tool("list_ce_credits", {})
    assert "No CE credits logged yet" in result[0].text


@pytest.mark.asyncio
async def test_list_ce_credits_populated(skill: CETrackingSkill) -> None:
    await skill.call_tool("log_ce_credit", {"course": "Course A", "hours": 3})
    await skill.call_tool("log_ce_credit", {"course": "Course B", "hours": 2.5})
    result = await skill.call_tool("list_ce_credits", {})
    assert "Course A" in result[0].text
    assert "Course B" in result[0].text
    assert "Total: 5.5 hours" in result[0].text


@pytest.mark.asyncio
async def test_ce_total_hours(skill: CETrackingSkill) -> None:
    await skill.call_tool("log_ce_credit", {"course": "X", "hours": 2})
    await skill.call_tool("log_ce_credit", {"course": "Y", "hours": 1.5})
    result = await skill.call_tool("list_ce_credits", {})
    assert "Total: 3.5 hours" in result[0].text


@pytest.mark.asyncio
async def test_unknown_tool_raises(skill: CETrackingSkill) -> None:
    with pytest.raises(ValueError, match="Unknown tool"):
        await skill.call_tool("unknown_tool", {})