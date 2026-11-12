---
name: triage
description: Pull your Jira backlog, prioritize by effort and impact, and suggest what to work on next. Use when the user says "triage", "what should I work on", "prioritize my backlog", or wants help deciding what to tackle next.
disable-model-invocation: true
---

Triage and prioritize the current backlog.

### 1. Fetch Backlog
- Use the Jira MCP tool to look up the current user
- Search for all tickets assigned to the current user that are not Done/Closed
- For each ticket, fetch: ticket ID, summary, status, priority, issue type, labels, and any due dates or sprint assignments

### 2. Assess Each Ticket
For each ticket, evaluate:
- **Impact**: how much value does completing this deliver? (high / medium / low)
- **Effort**: how much work is involved? Scan the codebase briefly if the ticket has technical notes. (small / medium / large)
- **Urgency**: is there a due date, sprint deadline, or blocker dependency? (urgent / normal / low)
- **Dependencies**: does anything block this, or does this block other work?

### 3. Prioritize
Sort tickets into a recommended order using this framework:
1. **Urgent blockers** - anything blocking others or past due
2. **High impact, small effort** - quick wins with real value
3. **High impact, medium effort** - core work
4. **Medium impact, small effort** - easy pickups
5. **Everything else** - backlog grooming candidates

### 4. Present
Format as a ranked list:

```
1. {TICKET-ID}: {summary}
   Impact: {high/med/low} | Effort: {sm/med/lg} | Status: {status}
   Why: {one sentence on why this should be next}

2. ...
```

End with:
- **Recommended next ticket** and a one-line rationale
- **Tickets worth deprioritizing or closing** if any look stale or irrelevant
- **Tickets that need clarification** before they can be worked on
