"""OpenAI-compatible planner client for healthcare agent skills.

The planner turns a free-text request into a structured plan naming the
skill and tool to invoke, plus tool arguments. It talks to any
OpenAI-compatible API and defaults to a local Ollama instance
(http://localhost:11434/v1) so no API key is required.

Education only. This tool never provides medical advice and never makes
clinical decisions; it only routes requests to local record-keeping skills.
"""

from __future__ import annotations

import json
import re
from typing import Any

from openai import AsyncOpenAI

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_API_KEY = "ollama"
DEFAULT_MODEL = "llama3"


class PlannerClient:
    """Routes natural-language requests to skill tools via an LLM."""

    def __init__(
        self,
        client: AsyncOpenAI | None = None,
        *,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
    ) -> None:
        if client is not None:
            self._client = client
        else:
            self._client = AsyncOpenAI(
                base_url=base_url or DEFAULT_BASE_URL,
                api_key=api_key or DEFAULT_API_KEY,
            )
        self.model = model or DEFAULT_MODEL

    async def plan(
        self,
        request: str,
        tools_description: str,
        *,
        temperature: float = 0.0,
    ) -> dict[str, Any]:
        """Return a plan dict: {"skill": str, "tool": str, "arguments": dict}."""
        system_prompt = (
            "You are a planner for a local healthcare record-keeping toolkit. "
            "Education only: never give medical advice, never diagnose, never "
            "recommend treatment. Only route requests to the available tools.\n\n"
            "Available tools:\n" + tools_description + "\n\n"
            "Reply with exactly one JSON object and nothing else:\n"
            '{"skill": "<skill name>", "tool": "<tool name>", "arguments": {...}}\n'
            "If the request does not match any tool, set skill to null and "
            "explain why in arguments.reason."
        )

        try:
            completion = await self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": request},
                ],
                temperature=temperature,
            )
            content = completion.choices[0].message.content or ""
        except Exception:
            return self._fallback_plan(request)

        return self._parse_plan(content, request)

    def _parse_plan(self, content: str, request: str) -> dict[str, Any]:
        try:
            match = re.search(r"\{.*\}", content, re.DOTALL)
            if not match:
                raise ValueError("no JSON object found")
            plan = json.loads(match.group(0))
        except Exception:
            return self._fallback_plan(request)

        if not isinstance(plan, dict):
            return self._fallback_plan(request)
        plan.setdefault("arguments", {})
        return plan

    def _fallback_plan(self, request: str) -> dict[str, Any]:
        """Keyword-based offline routing when the LLM is unavailable."""
        lower = request.lower()
        if any(word in lower for word in ["shift", "notes", "nurse"]):
            return {
                "skill": "shift-notes",
                "tool": "log_shift_note",
                "arguments": {"note": request},
            }
        if any(word in lower for word in ["continuing education", "ce ", "ce credit", "ceus"]):
            return {
                "skill": "ce-tracking",
                "tool": "log_ce_credit",
                "arguments": {"course": request},
            }
        if any(word in lower for word in ["medication", "reminder", "pill", "dose"]):
            return {
                "skill": "medication-reminders",
                "tool": "add_reminder",
                "arguments": {"medication": request},
            }
        return {
            "skill": None,
            "tool": None,
            "arguments": {
                "reason": "No matching healthcare skill found for this request."
            },
        }
