# Healthcare Agent Skills Template

A Model Context Protocol (MCP) server template providing agent skills for common healthcare workflows:

- **Shift Notes** — log personal shift notes (date, shift type, hours, free-text)
- **CE Tracking** — track continuing education credits with running totals
- **Medication Reminders** — schedule personal medication reminders

All data stays local in JSON files. No cloud sync, no API keys required.

> **Education only.** This template is for learning and personal productivity. It never provides medical advice, never diagnoses, never recommends treatment, and is not a legal medical record. Always follow your employer's policies, your licensure requirements, and your prescriber's instructions.

## Who This Is For

This template is built for healthcare workers (nurses, techs, clinicians) who want to experiment with local AI agents for personal productivity — **not for clinical decision-making**. It's also a learning resource for anyone studying MCP (Model Context Protocol), local LLMs via Ollama, or agent tool-calling patterns.

If you're new to MCP: think of it as a standard way for AI assistants (like Claude Desktop) to call tools on your computer. This repo gives you three ready-made tools plus a planner that routes your plain-English requests to the right tool.

Published by **Asdale Dynamics, LLC** — Dylan Asdale, RN → AI author & founder. Author of *The Massive AI Manual*. Hub: [dylanasdale.github.io](https://dylanasdale.github.io). Focus: beginner-friendly AI education, practical local-first tools, accessible life-admin helpers.

## Features

- **Local-first** — All records stored in a local JSON file (`~/.health_skills/data.json`)
- **OpenAI-compatible planner** — Route natural-language requests to skills via any OpenAI-compatible API; defaults to a local Ollama instance (`http://localhost:11434/v1`)
- **Zero secrets** — No API keys, no personal data in the repo
- **Well-tested** — 28 passing tests covering all skills and planner routing
- **MCP stdio server** — Compatible with any MCP client (Claude Desktop, Continue, etc.)
- **Offline-friendly** — Planner falls back to keyword routing when no LLM is available

## Quick Start

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install the package (editable mode so you can tweak code)
pip install -e .

# 3. Run the MCP server (for use with an MCP client like Claude Desktop)
health-skills

# Or try the demo planner right now — no LLM, no Ollama, no network needed:
python -m health_skills.planner_cli "log my night shift"
python -m health_skills.planner_cli "add CE credit for ACLS"
python -m health_skills.planner_cli "set medication reminder for lisinopril"
```

### What Just Happened?

The `planner_cli` uses a keyword-based fallback (no LLM required) to show which skill and tool would handle your request. You'll see JSON like:

```json
{
  "skill": "shift-notes",
  "tool": "log_shift_note",
  "arguments": { "note": "log my night shift" }
}
```

When you run the real MCP server (`health-skills`) and connect an MCP client, the planner can optionally call a real LLM (default: local Ollama) for smarter routing.

## Using with an MCP Client (e.g., Claude Desktop)

1. Make sure the package is installed: `pip install -e .`
2. Find your Claude Desktop config file:
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
   - Linux: `~/.config/Claude/claude_desktop_config.json`
3. Add this entry (adjust the path to where you cloned this repo):

```json
{
  "mcpServers": {
    "healthcare-skills": {
      "command": "health-skills",
      "cwd": "/full/path/to/healthcare-agent-skills-template"
    }
  }
}
```

4. Restart Claude Desktop. You'll see "healthcare-skills" in the MCP tools menu.

Now you can say things like:
- "Log a shift note for tonight — 12 hours, night shift, busy with 5 admits"
- "Add 4.5 CE hours for my ACLS renewal from AHA"
- "Remind me to take metformin 500mg at 8 AM daily"

The planner routes your request to the right tool, the tool runs locally, and the result comes back — all without leaving your machine.

## Available Tools

### Shift Notes (`shift-notes`)
Personal shift-logging for your own reference. Not a legal medical record.

| Tool | Description | Required Args |
|------|-------------|---------------|
| `log_shift_note` | Log a shift note | `date` (YYYY-MM-DD), `notes` |
| `list_shift_notes` | List all logged shift notes | (none) |

**Optional args for `log_shift_note`:** `shift_type` (e.g., "day", "night"), `hours` (number), `nurse_name` (your name/initials)

### CE Tracking (`ce-tracking`)
Track continuing education credits for personal organization. Does not verify licensure requirements.

| Tool | Description | Required Args |
|------|-------------|---------------|
| `log_ce_credit` | Log a CE credit | `course`, `hours` |
| `list_ce_credits` | List all CE credits with running total | (none) |

**Optional args for `log_ce_credit`:** `provider`, `date` (YYYY-MM-DD), `status` (e.g., "completed", "in-progress")

### Medication Reminders (`medication-reminders`)
Personal reminder scheduler. **Not medical advice.** Follow your prescriber and pharmacist.

| Tool | Description | Required Args |
|------|-------------|---------------|
| `add_reminder` | Add a medication reminder | `medication`, `time` (HH:MM) |
| `list_reminders` | List all reminders | (none) |
| `mark_reminder_taken` | Mark a reminder as taken | `reminder_id` (number from list) |

**Optional args for `add_reminder`:** `dosage`, `frequency` (e.g., "daily", "twice daily")

## Configuration

All settings are optional environment variables. Create a `.env` file in the project root (see `examples/env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `HEALTH_SKILLS_DATA_DIR` | `~/.health_skills` | Directory for JSON data file |
| `HEALTH_SKILLS_LLM_BASE_URL` | `http://localhost:11434/v1` | OpenAI-compatible API base URL (Ollama default) |
| `HEALTH_SKILLS_LLM_API_KEY` | `ollama` | API key (Ollama doesn't use it, but the client requires a string) |
| `HEALTH_SKILLS_LLM_MODEL` | `llama3` | Model name to use |

### Using a Local Ollama (Recommended)

1. Install Ollama: `curl -fsSL https://ollama.com/install.sh | sh`
2. Pull a model: `ollama pull llama3`
3. Start Ollama: `ollama serve` (runs on `http://localhost:11434`)
4. The planner will automatically use it — no config needed!

### Using a Different OpenAI-Compatible Endpoint

Set `HEALTH_SKILLS_LLM_BASE_URL` and `HEALTH_SKILLS_LLM_API_KEY` to point at any OpenAI-compatible API (vLLM, LM Studio, LocalAI, etc.).

## Running Tests

```bash
PYTHONPATH=src pytest -v
```

All 28 tests pass **offline** — no network, no LLM, no keys required. The planner tests use a keyword fallback, so they're deterministic and fast.

## Project Structure

```
healthcare-agent-skills-template/
├── examples/
│   └── env.example          # Example environment file (copy to .env)
├── src/health_skills/
│   ├── __init__.py
│   ├── store.py              # Thread-safe JSON file store
│   ├── planner.py            # OpenAI-compatible planner client
│   ├── shift_notes.py        # Shift notes skill
│   ├── ce_tracking.py        # CE tracking skill
│   ├── medication_reminders.py  # Medication reminders skill
│   ├── server.py             # MCP stdio server entry point
│   └── planner_cli.py        # Demo planner CLI
├── tests/
│   ├── conftest.py
│   ├── test_planner.py
│   ├── test_shift_notes.py
│   ├── test_ce_tracking.py
│   └── test_medication_reminders.py
├── LICENSE
├── README.md
├── STATUS.md
├── pyproject.toml
└── .gitignore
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