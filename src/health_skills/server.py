"""MCP server composing the healthcare agent skills.

Run with:  health-skills   (or python -m health_skills.server)
Education only, never medical advice. Published by Asdale Dynamics, LLC.
"""

from __future__ import annotations

import asyncio
import os
import sys
from typing import Any

import mcp.server.stdio
import mcp.types as types
from mcp.server import Server
from mcp.server.lowlevel.server import ServerRequestContext

from .ce_tracking import CETrackingSkill
from .medication_reminders import MedicationRemindersSkill
from .planner import PlannerClient
from .shift_notes import ShiftNotesSkill
from .store import JsonStore

SERVER_NAME = "healthcare-agent-skills"


def build_server(data_dir: str | None = None, planner: PlannerClient | None = None) -> Server:
    """Build the MCP server with all skills registered."""
    if data_dir is None:
        data_dir = os.path.join(os.path.expanduser("~"), ".health_skills")
    store = JsonStore(os.path.join(data_dir, "data.json"))

    skills = {
        "shift-notes": ShiftNotesSkill(store),
        "ce-tracking": CETrackingSkill(store),
        "medication-reminders": MedicationRemindersSkill(store),
    }
    planner_client = planner or PlannerClient()

    all_tools: list[types.Tool] = []
    for skill in skills.values():
        all_tools.extend(skill.list_tools())

    async def list_tools(
        context: ServerRequestContext, params: types.PaginatedRequestParams | None
    ) -> types.ListToolsResult:
        return types.ListToolsResult(tools=all_tools)

    async def call_tool(
        context: ServerRequestContext, params: types.CallToolRequestParams
    ) -> types.CallToolResult:
        name = params.name
        arguments = params.arguments or {}
        for skill in skills.values():
            for tool in skill.list_tools():
                if tool.name == name:
                    result = await skill.call_tool(name, arguments)
                    return types.CallToolResult(content=result)
        raise ValueError(f"Unknown tool: {name}")

    server = Server(
        SERVER_NAME,
        version="0.1.0",
        on_list_tools=list_tools,
        on_call_tool=call_tool,
    )
    return server


async def _run(data_dir: str | None = None) -> None:
    server = build_server(data_dir)
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


def main() -> None:
    asyncio.run(_run())


if __name__ == "__main__":
    main()