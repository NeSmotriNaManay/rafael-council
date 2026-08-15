# Council governance

## Severity

- P0 — critical: active or imminent catastrophic harm, compromise, corruption, or service loss.
- P1 — high: material security, legal, financial, reliability, or user harm.
- P2 — medium: significant degradation with a viable workaround.
- P3 — low: localized defect or friction.
- P4 — improvement: valuable enhancement without current defect.

## Decisions

Allowed decisions are `APPROVED`, `REJECTED`, `NEEDS_RESEARCH`, `OWNER_DECISION`, `EXPERIMENT`, and `BACKLOG`.

The MVP requires votes from at least 60% of the selected voting panel. Missing quorum yields `NEEDS_RESEARCH`. Weighted plurality decides otherwise; a tie yields `OWNER_DECISION`. Every non-winning vote is preserved as dissent.

## Veto

A blocker is valid only when all are true:

1. the agent has configured veto authority;
2. the finding area intersects that authority;
3. severity is P0 or P1;
4. evidence and rationale are non-empty.

A valid veto yields `REJECTED` for the finding. Invalid veto attempts remain visible in the audit record.

## Finding identity

IDs have the form `RAF-<AREA>-NNN`. Counters are unique within a run and area. Findings are never silently deleted; they may be superseded or withdrawn with a reason.
