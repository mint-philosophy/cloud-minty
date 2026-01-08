---
description: CloudMinty session closure protocol - document work, archive session
---

# CloudMinty End Protocol

**The session is not over until work is documented. If it's not written down, it didn't happen.**

---

## Pre-Check

- Work incomplete but stopping for a while? → Use `/suspend` instead
- Goal incomplete but session truly ending? → Document what's left, use `"status": "aborted"`

---

## End Checklist

### 1. Finalize Session Log

- Add final entry to `sessions/active/[SESSION_ID].md`: accomplishments, blockers, handoff notes
- Review and list ALL tasks completed

### 2. Update Project Logs (if applicable)

For EACH project touched, append handoff entry to `projects/[project]/LOG.md`:

```bash
cat >> "projects/[project]/LOG.md" << 'EOF'

## YYYY-MM-DD | CloudMinty-xxxx

**Work**: [What you did — 1-2 sentences]
**Decisions**: [Key choices made and rationale — or "None"]
**State**: [Current status, blockers, what's next]
**Session**: `YYYYMMDD-HHMMSS-xxxx`
EOF
```

### 3. Archive Session

- Update `[SESSION_ID].json`: set `"status": "completed"`, add `"end_time"`, add `"summary"`
- Move files: `mv sessions/active/[SESSION_ID].* sessions/completed/`
- Verify: `ls sessions/active/[SESSION_ID].* 2>&1` (should fail)

### 4. Skill Check

- Review what you did this session
- Ask: "Is there a reusable pattern here that future agents should know?"
- If yes → create skill in `.claude/skills/[name]/SKILL.md`

---

## Sign-Off

Report: Session ID, work summary, handoff notes.

End with a unique aphorism inspired by the work done — wry, warm, with emojis.

**CloudMinty-[last-4] signing off.**
