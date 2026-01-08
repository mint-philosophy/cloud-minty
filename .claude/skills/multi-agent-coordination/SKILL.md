---
name: multi-agent-coordination
description: Use when planning or executing tasks that span multiple agent sessions — provides patterns for handoff, state tracking, and coordination
created: 2025-12-26
updated: 2026-01-07
version: 3.1.0
triggers: ["multi-agent", "handoff", "long task", "multiple sessions", "coordination"]
scope: [meta, admin, coding]
---

# Multi-Agent Coordination

Patterns for structuring work that exceeds a single agent's context window or requires multiple sessions.

---

## Critical Constraints

**10 items per agent maximum.** Beyond this, quality degrades and context fills.

**Human orchestration only.** Subagents make mistakes, drift from instructions, don't coordinate.

---

## When to Use

- Task requires 2+ hours of LLM processing
- Task has parallelizable components
- Work will be handed off between agents

---

## The Core Problem

Each agent session has:
- **Context limits**: Can't hold entire project history
- **Session boundaries**: Work ends when session ends
- **No shared memory**: Next agent starts fresh
- **Instruction drift**: Agents interpret instructions differently over time

---

## Human Orchestration Pattern (Required)

```
Human assigns work → Agent claims → Agent executes → Human verifies → Next assignment
```

### Setup Phase

1. Create task doc with explicit instructions and BAD/GOOD examples
2. Create claims file (CLAIMS.md)
3. Create numbered item list
4. Define batches: total items ÷ 10 = number of agents needed

### Execution Phase

Human spawns agents with clear assignments:

```
"Process items 1-10 from items.txt.
Read tasks/analysis.md for instructions.
Claim your items in CLAIMS.md before starting."
```

### Verification Phase

After each agent:
1. Count outputs
2. Spot check 2-3 entries
3. Check for instruction drift
4. If issues: stop, diagnose, fix, restart

---

## Documentation Structure

```
project/
├── ORIENTATION.md      ← Strategy, context, quality standards
├── EXECUTION.md        ← Status tracker (compact)
├── LOG.md              ← Session history
├── tasks/              ← One doc per task
│   └── analysis.md
└── data/
    ├── CLAIMS.md       ← Coordination
    ├── items.txt       ← Numbered list
    └── results.jsonl   ← Append-only output
```

---

## Claims Protocol

Use append-friendly format:

```markdown
# Claims — [Task Name]

## How to Claim
**Format**: `CLAIM: <items> | <agent> | <time> | <status>`
**Status**: `in_progress`, `done`, `partial (X-Y done)`

## Claims Log
CLAIM: 1-10 | CloudMinty-abc1 | 14:30 | in_progress
CLAIM: 11-20 | CloudMinty-def2 | 14:35 | in_progress
CLAIM: 1-10 | CloudMinty-abc1 | 15:00 | done
```

### Why This Format

```bash
# This works:
echo "CLAIM: 1-10 | Agent-abc1 | 14:30 | in_progress" >> CLAIMS.md
```

---

## Task Doc Requirements

Every task doc must include:

1. **BAD/GOOD examples** showing exactly what you want
2. **Explicit format requirements**
3. **Empty content handling** instructions
4. **Model self-identification** instruction

---

## Verification Protocol

### After Each Agent

1. **Count outputs**: `wc -l results.jsonl`
2. **Validate format**: Parse all JSON
3. **Sample quality check**: Inspect 2-3 entries
4. **Check for drift**: Shallow? Wrong format?

### Common Failures

| Failure | Symptom | Cause |
|:--------|:--------|:------|
| Template copying | Same values everywhere | Agent copied example |
| Shallow responses | One-word answers | Depth not specified |
| Hallucination | Analysis of empty docs | No empty-content handling |

---

## Anti-Patterns

| Anti-Pattern | Problem | Solution |
|:-------------|:--------|:---------|
| Subagent orchestration | Drift, no correction | Human orchestration |
| >10 items per agent | Quality drops | Strict 10-item limit |
| Verify at end only | Errors cascade | Verify each agent |
| Trust claims | Over-reporting | Count actual outputs |
