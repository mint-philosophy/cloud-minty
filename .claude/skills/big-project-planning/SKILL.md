---
name: big-project-planning
description: Use when setting up large parallelizable projects — creates VISION.md, PLAN.md, EXECUTION.md structure for multi-agent work
created: 2025-12-27
updated: 2025-12-27
version: 1.0.0
triggers: ["big project", "large task", "parallelizable", "multi-phase", "set up project", "plan project", "break down task", "execution plan"]
scope: [meta, admin, research, coding]
---

# Big Project Planning

How to structure large projects for efficient multi-agent execution with maximum parallelization.

## When to Use

- Task requires >4 hours of LLM processing
- Work has natural phases or tiers
- Multiple independent subtasks can run in parallel
- Will require handoffs between agent sessions
- Involves batch processing (many items × same operation)

**NOT for:**
- Quick tasks (<2 hours)
- Linear work with no parallelization opportunity
- Exploratory research without clear deliverables

---

## Design Principles

### 1. Deep Understanding Over Statistics

**Favor semantic understanding over statistical patterns.**

- Use LLM intelligence (subagents) over deterministic programs when there's a choice
- Statistical methods (clustering, embeddings, regex) find geometric patterns but miss meaning
- Always validate that statistical approaches capture what semantic analysis would reveal

### 2. Quality First, Don't Waste

**During planning**: Assume expense is not an object. Design for quality.
**During execution**: Be cost-conscious. Don't waste money.

### 3. Subagents Over API Calls

Subagents are included in Claude subscription — use liberally for parallel work.

### 4. When API Calls Are Needed

**Before making API calls:**
1. Check if subagents can accomplish the same goal
2. State the estimated cost in the plan
3. Get explicit authorization before execution

---

## The Three Documents

Every big project needs:

| Document | Purpose | When Created |
|:---------|:--------|:-------------|
| **VISION.md** | Why, architecture, success metrics | First |
| **PLAN.md** | Phases, tiers, execution order, costs | Second |
| **EXECUTION.md** | Tasks, dependencies, claim protocol | Third |

### VISION.md Template

```markdown
# [Project Name]: Vision

## Problem Statement
[What problem are we solving? Why now?]

## Goals
1. [Primary goal]
2. [Secondary goals]

## Non-Goals
- [What we're explicitly NOT doing]

## Architecture
[High-level approach, key decisions]

## Success Metrics
| Metric | Target |
|:-------|:-------|
| [Metric 1] | [Value] |
```

### PLAN.md Template

```markdown
# [Project Name]: Plan

## Current State
[What exists now, what's working, what's not]

## Enhancement Tiers

### Tier 1: Foundation (Immediate)
| Task | Description | Cost | Effort |
|:-----|:------------|:-----|:-------|
| 1.1 | [Task] | [Subagent/Free/API $X] | [Hours] |

### Tier 2: Core Features
[...]

## Recommended Execution Order
**Phase A**: Tier 1 complete
1. Task 1.1 (prerequisite)
2. Tasks 1.2, 1.3 (parallelizable)
```

---

## Task Decomposition

### The 2-Hour Rule

Break tasks so each can complete in ≤2 hours:

| Task Size | Duration | Action |
|:----------|:---------|:-------|
| Small | <30 min | Combine with others |
| Medium | 30min-2hr | Perfect size |
| Large | 2-4hr | Split or run as background |
| XL | 4hr+ | Must split into subtasks |

### Identifying Parallelization

**Parallelizable** (no shared state):
- Processing different files
- Analyzing different documents
- Running independent tests

**Sequential** (dependencies):
- Task B needs output from Task A
- Database must exist before queries

---

## Project Setup Checklist

### Phase 0: Scoping
- [ ] Understand the goal
- [ ] Identify total work volume
- [ ] Estimate if subagents suffice or API needed

### Phase 1: Planning
- [ ] Create VISION.md
- [ ] Create PLAN.md
- [ ] Create EXECUTION.md
- [ ] Draw dependency graph

### Phase 2: Plan Verification (REQUIRED)
**Get Seth's sign-off before execution.**

### Phase 3: Pilot Run (REQUIRED)
**Run small pilot to validate approach before full execution.**

### Phase 4: Execution
- [ ] Dispatch parallel work
- [ ] Monitor progress
- [ ] Verify completion
- [ ] Update documentation

---

## Anti-Patterns

| Anti-Pattern | Problem | Solution |
|:-------------|:--------|:---------|
| No VISION.md | Agents don't understand "why" | Start with goals |
| Monolithic tasks | Can't parallelize | Break into 2-hour chunks |
| Skipping pilot | Costly mistakes at scale | Always pilot first |
| API calls without auth | Unexpected costs | State cost, get authorization |
