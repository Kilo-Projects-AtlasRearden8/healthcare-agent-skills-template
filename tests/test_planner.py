"""Tests for the planner client (offline/fallback mode)."""

from __future__ import annotations

import pytest

from health_skills.planner import DEFAULT_API_KEY, DEFAULT_BASE_URL, DEFAULT_MODEL, PlannerClient


class _FakeClient:
    """Fake client that returns a predetermined response, mimicking AsyncOpenAI."""

    def __init__(self, response: str) -> None:
        self._response = response

    class _Completions:
        def __init__(self, outer):
            self._outer = outer

        async def create(self, **kwargs):
            class _Choice:
                message = type("obj", (), {"content": self._outer._response})()

            class _Resp:
                choices = [_Choice()]

            return _Resp()

    class _Chat:
        def __init__(self, outer):
            self.completions = _FakeClient._Completions(outer)

    def __init__(self, response: str) -> None:
        self._response = response
        self.chat = _FakeClient._Chat(self)


@pytest.mark.asyncio
async def test_planner_offline_fallback_shift_notes(planner_tools_description: str) -> None:
    planner = PlannerClient(client=_FakeClient(""))  # triggers fallback
    plan = await planner.plan("log my night shift notes", planner_tools_description)
    assert plan["skill"] == "shift-notes"
    assert plan["tool"] == "log_shift_note"
    assert "note" in plan["arguments"]


@pytest.mark.asyncio
async def test_planner_offline_fallback_ce_tracking(planner_tools_description: str) -> None:
    planner = PlannerClient(client=_FakeClient(""))
    plan = await planner.plan("add CE credit for ACLS course", planner_tools_description)
    assert plan["skill"] == "ce-tracking"
    assert plan["tool"] == "log_ce_credit"


@pytest.mark.asyncio
async def test_planner_offline_fallback_med_reminders(planner_tools_description: str) -> None:
    planner = PlannerClient(client=_FakeClient(""))
    plan = await planner.plan("set a medication reminder for lisinopril", planner_tools_description)
    assert plan["skill"] == "medication-reminders"
    assert plan["tool"] == "add_reminder"


@pytest.mark.asyncio
async def test_planner_offline_no_match(planner_tools_description: str) -> None:
    planner = PlannerClient(client=_FakeClient(""))
    plan = await planner.plan("what's the weather today", planner_tools_description)
    assert plan["skill"] is None
    assert "reason" in plan["arguments"]


@pytest.mark.asyncio
async def test_planner_llm_valid_json(planner_tools_description: str) -> None:
    # Simulate LLM returning valid JSON
    response = '{"skill": "shift-notes", "tool": "list_shift_notes", "arguments": {}}'
    planner = PlannerClient(client=_FakeClient(response))
    plan = await planner.plan("show my shift notes", planner_tools_description)
    assert plan["skill"] == "shift-notes"
    assert plan["tool"] == "list_shift_notes"
    assert plan["arguments"] == {}


@pytest.mark.asyncio
async def test_planner_llm_invalid_json_fallback(planner_tools_description: str) -> None:
    # LLM returns garbage -> fallback
    planner = PlannerClient(client=_FakeClient("not json at all"))
    plan = await planner.plan("log shift note", planner_tools_description)
    assert plan["skill"] == "shift-notes"


def test_planner_defaults() -> None:
    # Just ensure constructor doesn't crash and uses defaults
    planner = PlannerClient()
    # openai library normalizes base_url with trailing slash
    assert str(planner._client.base_url).rstrip("/") == DEFAULT_BASE_URL
    assert planner._client.api_key == DEFAULT_API_KEY
    assert planner.model == DEFAULT_MODEL