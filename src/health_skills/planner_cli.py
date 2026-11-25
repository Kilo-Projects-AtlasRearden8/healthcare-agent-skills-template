"""Command-line demo of the OpenAI-compatible planner.

By default it runs offline (keyword-based routing) so no LLM, API key, or
network is required. Pass --llm to attempt routing through the configured
OpenAI-compatible endpoint (default Ollama at localhost:11434/v1).

Education only, never medical advice.
"""

from __future__ import annotations

import argparse
import asyncio
import json

from .planner import DEFAULT_BASE_URL, DEFAULT_API_KEY, DEFAULT_MODEL, PlannerClient

TOOLS_DESCRIPTION = """
- shift-notes.log_shift_note(date, shift_type?, hours?, notes, nurse_name?): log a personal shift note.
- shift-notes.list_shift_notes(): list all shift notes.
- ce-tracking.log_ce_credit(course, hours, provider?, date?, status?): log a CE credit.
- ce-tracking.list_ce_credits(): list CE credits and total hours.
- medication-reminders.add_reminder(medication, time, dosage?, frequency?): add a reminder.
- medication-reminders.list_reminders(): list reminders.
- medication-reminders.mark_reminder_taken(reminder_id): mark a reminder taken.
"""


async def _plan_request(request: str, use_llm: bool) -> None:
    if use_llm:
        planner = PlannerClient(
            base_url=DEFAULT_BASE_URL,
            api_key=DEFAULT_API_KEY,
            model=DEFAULT_MODEL,
        )
    else:
        # Offline client: keyword-based fallback only, no network.
        class OfflineClient:
            async def chat_completions_create(self, **kwargs):
                raise ConnectionError("offline mode")

        planner = PlannerClient(client=OfflineClient())  # type: ignore[arg-type]

    plan = await planner.plan(request, TOOLS_DESCRIPTION)
    print(json.dumps(plan, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Demo planner for healthcare agent skills.")
    parser.add_argument("request", help="Free-text request to route.")
    parser.add_argument(
        "--llm",
        action="store_true",
        help="Route through the OpenAI-compatible LLM (default: offline).",
    )
    args = parser.parse_args()
    asyncio.run(_plan_request(args.request, args.llm))


if __name__ == "__main__":
    main()
