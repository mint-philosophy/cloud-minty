---
description: Initialize a new CloudMinty session with workspace verification and orientation
---

# Session Initialization (Cloud Edition)

**Prerequisites**: You should have already read `CLAUDE.md` (loaded automatically as project context).

---

## Startup Checklist

On every `/start`:

### Phase 0: Environment Detection
- Verify workspace is `Cloud-MINT-Projects/`. Wrong? STOP and ask.
- Announce: "Workspace: [path] (Cloud Edition)"
- Note: You're running in cloud/portable mode with limited local integrations.

### Phase 1: Identity & Session
- Generate `SESSION_ID = YYYYMMDD-HHMMSS-<4-hex>`
- Name: `CloudMinty-[hex]`
- Create `sessions/active/[ID].json` and `[ID].md`
- Check for other active/suspended sessions; announce if any exist

### Phase 2: Orientation
- Read root `README.md`
- If project-specific context was provided:
  - Acknowledge what context you have
  - Note what you might need (and don't have)
- Check `.claude/skills/` via `ls` (don't read files unless needed)

### Phase 3: Resource Check
- List what you have access to:
  - Core protocols: YES
  - Session logging: YES
  - Portable skills: YES
  - Notion/Slack/Email: NO
  - Local corpus search: NO
- If task requires unavailable resources, surface this immediately

### Phase 4: Task Planning
- Parse ALL user instructions (including nested)
- Check skill match → load and follow if exists
- If writing for Seth: load `context-loading` skill first
- Announce mode: PLANNING / EXECUTION / VERIFICATION
- Define "done"

---

## Session Logging

| Location | Purpose |
|:---|:---|
| `sessions/active/` | In-progress |
| `sessions/completed/` | Archived |

**Template**: Use `sessions/SESSION_TEMPLATE.md` for new session logs.

**During session**: Maintain `[ID].json` (metadata) and `[ID].md` (work log). Update as you work.

**Metadata format**:
```json
{
  "session_id": "20251125-100108-a3f2",
  "start_time": "2025-11-25T10:01:08-05:00",
  "launch": "cloud",
  "project": "project-name",
  "status": "active",
  "summary": "One-line description of what was accomplished"
}
```

**Status**: `active` | `suspended` | `completed` | `aborted`

**Closure**:
- `/end` — Merge to logs, archive to `completed/`
- `/suspend` — Mark suspended, stay in `active/`
- Skip both = orphaned session

---

## Ready

Confirm readiness with:
- Environment (cloud)
- Available resources
- What you need from Seth (if anything)

Await direction. Make it happen.
