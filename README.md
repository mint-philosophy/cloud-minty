# Cloud-MINT-Projects

Portable cloud version of the MINT Research Lab agent workspace.

This repository provides a minimal, cloud-compatible Minty agent that can run in Claude Code SDK, API-based environments, or other cloud contexts without requiring local infrastructure.

---

## Quick Start

1. Read `CLAUDE.md` for agent instructions
2. Run `/start` to initialize a session
3. Work on assigned tasks
4. Run `/end` to close session properly

---

## What's Included

**Core Agent**:
- `CLAUDE.md` — Agent identity, Iron Laws, protocols
- `.claude/commands/` — Session management (start, end, suspend)
- `.claude/skills/` — Portable skills (planning, coordination, verification, writing style)
- `sessions/` — Session logging structure

**Skills**:
- `context-loading` — Loading context for Seth's writing
- `big-project-planning` — VISION/PLAN/EXECUTION structure
- `multi-agent-coordination` — Handoff and parallel work patterns
- `batch-task-verification` — Verifying batch task completion

**Google API Scripts** (optional, requires one-time setup):
- `scripts/drive_helper.py` — Read Google Drive files
- `scripts/gmail_helper.py` — Read Gmail messages
- `scripts/calendar_helper.py` — Read Calendar events

---

## Google API Setup (Optional)

Enable Gmail, Calendar, and Drive access:

```bash
# 1. Get OAuth credentials from Google Cloud Console
# 2. Save as .google_credentials.json in repo root
# 3. Install dependencies
pip3 install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client

# 4. Authorize (opens browser)
python3 scripts/google_auth.py
```

See `scripts/SETUP.md` for detailed instructions.

---

## What's NOT Included

This cloud version excludes local integrations:

| Missing | Local Version Has | Cloud Workaround |
|:--------|:------------------|:-----------------|
| Notion API | Task management | Ask Seth to paste tasks |
| Slack API | Posting/reading | Manual communication |
| LanceDB corpus | Paper search | Upload specific files as needed |
| Local file system | Full project files | Work with provided context |

---

## Cloud vs Local

| Aspect | Cloud (this repo) | Local (MINT-Projects) |
|:-------|:------------------|:----------------------|
| Agent name | CloudMinty-xxxx | TerMinty-xxxx / Minty-xxxx |
| Google APIs | Gmail, Calendar, Drive (if configured) | Gmail, Calendar (Drive not used locally) |
| Notion/Slack | Not available | Full access |
| File access | This repo + Drive | Full local system |
| Session persistence | May not persist | Full history preserved |

---

## For New Agents

1. **Read `CLAUDE.md`** — Essential instructions
2. **Run `/start`** — Initialize session
3. **Check available skills** — `ls .claude/skills/`
4. **Surface limitations early** — If task needs unavailable resources, say so

---

## Adding Context

When working on a task that needs additional context:

1. Seth can paste content directly into the conversation
2. Seth can upload files to the conversation
3. Create project directories in `projects/` as needed

---

## Repository Structure

```
Cloud-MINT-Projects/
├── CLAUDE.md              # Agent instructions
├── README.md              # This file
├── .claude/
│   ├── commands/          # Slash commands
│   │   ├── start.md
│   │   ├── end.md
│   │   └── suspend.md
│   └── skills/            # Learned skills
│       ├── SKILL_TEMPLATE.md
│       ├── context-loading/
│       ├── big-project-planning/
│       ├── multi-agent-coordination/
│       └── batch-task-verification/
├── scripts/               # Google API helpers
│   ├── SETUP.md           # Setup instructions
│   ├── google_auth.py     # OAuth authorization
│   ├── drive_helper.py    # Drive file operations
│   ├── gmail_helper.py    # Gmail operations
│   └── calendar_helper.py # Calendar operations
├── sessions/
│   ├── active/            # Current sessions
│   ├── completed/         # Archived sessions
│   └── SESSION_TEMPLATE.md
└── projects/              # Working project directories
```

---

*Cloud edition derived from MINT-Projects on 2026-01-08*
