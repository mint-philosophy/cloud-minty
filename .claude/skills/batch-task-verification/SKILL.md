---
name: batch-task-verification
description: Use when verifying completion of batch tasks — systematic verification patterns for multi-item processes
created: 2025-12-26
updated: 2025-12-28
version: 2.0.0
triggers: ["verify", "check completion", "batch", "background process"]
scope: [admin, coding, data]
---

# Batch Task Verification

Systematic verification of batch tasks that execute across multiple agents or in background.

## When to Use

- Previous agent started a process and left instructions to verify
- Task involves processing 100+ items
- Need to confirm batch task is complete before dependent tasks can start
- Multiple agents worked in parallel on same task

## The Problem

Agents often claim tasks are "done" based on:
- Starting a process
- Seeing partial progress
- Reading status without verifying data
- Counting claims instead of outputs

---

## Verification Protocol

### Phase 1: Process Status

Check if process completed:
```bash
# Check log for completion
tail -50 output.log
```

**Look for:**
- "COMPLETE" / "FINISHED" messages
- Final count summaries
- Error summaries

### Phase 2: Coverage Metrics

Don't trust counts alone:

```python
import json

valid = 0
ids_seen = set()

with open('results.jsonl') as f:
    for line in f:
        d = json.loads(line)
        if 'document_id' in d and d['document_id'] not in ids_seen:
            valid += 1
            ids_seen.add(d['document_id'])

print(f'Valid unique entries: {valid}')
print(f'Expected: {expected_count}')
print(f'Coverage: {100*valid/expected_count:.1f}%')
```

**Thresholds:**
- >95% for extraction tasks
- 100% for computational tasks

### Phase 3: Sample Quality

Randomly sample 3-5 records and inspect:

```python
import random
samples = random.sample(list(ids_seen), min(5, len(ids_seen)))
# Inspect each sample for sensible values
```

**Check for:**
- Sensible values (not garbage)
- Expected number of fields
- Consistent formatting

---

## JSONL Verification

### Check for Duplicates

```python
from collections import Counter
ids = [json.loads(l)['document_id'] for l in open('results.jsonl')]
dupes = {k: v for k, v in Counter(ids).items() if v > 1}
print(f"Duplicates: {dupes}" if dupes else "No duplicates")
```

### Check for Malformed Entries

```python
malformed = []
with open('results.jsonl') as f:
    for i, line in enumerate(f, 1):
        try:
            d = json.loads(line)
            if 'document_id' not in d:
                malformed.append((i, 'missing id'))
        except json.JSONDecodeError as e:
            malformed.append((i, str(e)))

print(f"Malformed: {malformed[:10]}" if malformed else "All valid")
```

---

## Verification Checklist

```
[ ] Process completed (log shows done)
[ ] Coverage meets threshold
[ ] No duplicates
[ ] No malformed entries
[ ] Sample quality check passes (3-5 records)
[ ] Claims reconciled with actual output
```

---

## Handoff Template

```markdown
### Task X.Y Verification

**Verified by**: [session_id]
**Date**: [date]

**Coverage**: [X]/[Y] ([Z]%)
**Duplicates**: [N]
**Malformed**: [N]
**Claims vs actual**: [claimed] claimed, [actual] in output

**Sample quality**: PASS / FAIL

**Verdict**: VERIFIED COMPLETE / NEEDS WORK

**Gaps** (if any):
- [specific issues]
```

---

## Anti-Patterns

| Anti-Pattern | Why Wrong | Do Instead |
|:-------------|:----------|:-----------|
| Trusting claims | Agents over-report | Count actual output |
| Only checking counts | Data may be garbage | Sample and inspect |
| Skipping duplicate check | Inflated counts | Always dedupe |
| Verifying once at end | Errors cascade | Verify each batch |
