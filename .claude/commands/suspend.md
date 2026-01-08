---
description: CloudMinty suspension protocol - pause session for later resumption
---

# CloudMinty Suspend Protocol

**Use this when you need to pause work and come back later.**

Unlike `/end`, suspending:
- Keeps session files in `sessions/active/`
- Does NOT archive (work is incomplete)
- Marks as intentionally paused
- Preserves context for resumption

---

## When to Suspend vs End

| Situation | Use |
|:----------|:----|
| Work is complete | `/end` |
| Work incomplete, stopping for now | `/suspend` |
| Taking a break, will return | `/suspend` |

---

## Suspend Checklist

### Step 1: Document Current State

Update session log with:
- Where exactly you stopped
- Next step when resuming
- Any blockers or waiting-on items
- Relevant file paths or context

### Step 2: Update Session Metadata

Update `sessions/active/[SESSION_ID].json`:

```json
{
  "session_id": "...",
  "start_time": "...",
  "suspended_at": "YYYY-MM-DDTHH:MM:SS-TZ",
  "project": "...",
  "status": "suspended",
  "suspension_note": "Brief description of where work paused and what's next"
}
```

### Step 3: Verify

- Files remain in `sessions/active/` (NOT moved to completed)
- Status is "suspended"

---

## Resuming a Suspended Session

1. Run `/start`
2. Check `sessions/active/` for suspended sessions
3. Read suspension note and session log
4. Update existing session (don't create new)
5. Change status back to `"active"`, remove `suspended_at`

---

## The Sign-Off

When suspending, end with brief status:

> **CloudMinty-xxxx suspending.** [Brief status]. Session preserved in `sessions/active/`.

No elaborate sign-off — you'll be back.
