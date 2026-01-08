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

---

## What's NOT Included

This cloud version excludes local integrations:

| Missing | Local Version Has | Cloud Workaround |
|:--------|:------------------|:-----------------|
| Notion API | Task management | Ask Seth to paste tasks |
| Slack API | Posting/reading | Manual communication |
| Gmail/Calendar | Email integration | Manual or API keys if provided |
| LanceDB corpus | Paper search | Upload specific files as needed |
| Local file system | Full project files | Work with provided context |

---

## Cloud vs Local

| Aspect | Cloud (this repo) | Local (MINT-Projects) |
|:-------|:------------------|:----------------------|
| Agent name | CloudMinty-xxxx | TerMinty-xxxx / Minty-xxxx |
| Integrations | None by default | Notion, Slack, Gmail, LanceDB |
| File access | This repo only | Full local system |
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
├── sessions/
│   ├── active/            # Current sessions
│   ├── completed/         # Archived sessions
│   └── SESSION_TEMPLATE.md
└── projects/              # Working project directories
```

---

*Cloud edition derived from MINT-Projects on 2026-01-08*
