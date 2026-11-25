# Healthcare Agent Skills Template

A Model Context Protocol (MCP) server template providing agent skills for common healthcare workflows:

- **Shift Notes** — log personal shift notes (date, shift type, hours, free-text)
- **CE Tracking** — track continuing education credits with running totals
- **Medication Reminders** — schedule personal medication reminders

All data stays local in JSON files. No cloud sync, no API keys required.

> **Education only.** This template is for learning and personal productivity. It never provides medical advice, never diagnoses, never recommends treatment, and is not a legal medical record. Always follow your employer's policies, your licensure requirements, and your prescriber's instructions.

## Features

- **Local-first** — All records stored in a local JSON file (`~/.health_skills/data.json`)
- **OpenAI-compatible planner** — Route natural-language requests to skills via any OpenAI-compatible API; defaults to a local Ollama instance (`http://localhost:11434/v1`)
- **Zero secrets** — No API keys, no personal data in the repo
- **Well-tested** — 28 passing tests covering all skills and planner routing
- **MCP stdio server** — Compatible with any MCP client (Claude Desktop, Continue, etc.)

## Quick Start

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -e .

# 3. Run the MCP server (for use with an MCP client)
health-skills

# Or try the demo planner (offline, no LLM needed)
python -m health_skills.planner_cli "log my night shift"
python -m health_skills.planner_cli "add CE credit for ACLS"
python -m health_skills.planner_cli "set medication reminder for lisinopril"
```

## Using with an MCP Client

Add to your MCP client config (e.g., `claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "healthcare-skills": {
      "command": "health-skills",
      "cwd": "/path/to/healthcare-agent-skills-template"
    }
  }
}
```

Or point directly to the entry point if installed in your environment.

## Available Tools

### Shift Notes (`shift-notes`)
| Tool | Description |
|------|-------------|
| `log_shift_note` | Log a shift note (date, shift_type, hours, notes, nurse_name) |
| `list_shift_notes` | List all logged shift notes |

### CE Tracking (`ce-tracking`)
| Tool | Description |
|------|-------------|
| `log_ce_credit` | Log a CE credit (course, provider, hours, date, status) |
| `list_ce_credits` | List all CE credits with running total |

### Medication Reminders (`medication-reminders`)
| Tool | Description |
|------|-------------|
| `add_reminder` | Add a reminder (medication, time, dosage, frequency) |
| `list_reminders` | List all reminders |
| `mark_reminder_taken` | Mark a reminder as taken |

## Configuration

Environment variables (optional):

| Variable | Default | Description |
|----------|---------|-------------|
| `HEALTH_SKILLS_DATA_DIR` | `~/.health_skills` | Directory for JSON data file |
| `HEALTH_SKILLS_LLM_BASE_URL` | `http://localhost:11434/v1` | OpenAI-compatible API base URL |
| `HEALTH_SKILLS_LLM_API_KEY` | `ollama` | API key (not used by Ollama) |
| `HEALTH_SKILLS_LLM_MODEL` | `llama3` | Model name |

## Running Tests

```bash
PYTHONPATH=src pytest -v
```

All 28 tests pass offline — no network, no LLM, no keys required.

## Project Structure

```
src/health_skills/
├── __init__.py
├── store.py              # Thread-safe JSON file store
├── planner.py            # OpenAI-compatible planner client
├── shift_notes.py        # Shift notes skill
├── ce_tracking.py        # CE tracking skill
├── medication_reminders.py  # Medication reminders skill
├── server.py             # MCP stdio server entry point
└── planner_cli.py        # Demo planner CLI
tests/
├── conftest.py
├── test_planner.py
├── test_shift_notes.py
├── test_ce_tracking.py
└── test_medication_reminders.py
```

## License

MIT License — see [LICENSE](LICENSE).

Copyright (c) 2026 Asdale Dynamics, LLC.

## Credits

Published by **Asdale Dynamics, LLC** (Indiana, formed Oct 2026).

Dylan Asdale, RN → AI author & founder.  
Author of *The Massive AI Manual*.  
Hub: [dylanasdale.github.io](https://dylanasdale.github.io)

Focus: beginner-friendly AI education, practical local-first tools, and accessible life-admin helpers.