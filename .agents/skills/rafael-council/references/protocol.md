# Rafael Council protocol reference

## Finding contract

Every finding contains:

- `id` in `RAF-<AREA>-NNN` format;
- product, area, and author agent;
- problem and concrete evidence;
- impact and risk;
- P0-P4 severity;
- recommendation and estimated effort;
- confidence from 0 to 1;
- independent 1-5 scores for impact, risk, implementation cost, and implementation complexity;
- council votes, decision, and status.

P0 is critical, P1 high, P2 medium, P3 low, and P4 an improvement. Missing evidence is a research gap, not permission to invent evidence.

## Decision contract

Allowed outcomes: `APPROVED`, `REJECTED`, `NEEDS_RESEARCH`, `OWNER_DECISION`, `EXPERIMENT`, and `BACKLOG`.

Require votes from at least 60% of the selected voting panel. Use confidence-weighted plurality after quorum. A tie is `OWNER_DECISION`; missing quorum is `NEEDS_RESEARCH`. Preserve every non-winning vote as dissent.

## Veto contract

Security, IAM, Privacy, Legal, AI Safety, and Architecture agents have only the veto areas declared in `agents/catalog.toml`. A blocker is valid only for an evidence-backed P0/P1 finding in one of those exact areas. Record invalid attempts without blocking.

## Chairman boundary

The chairman enforces isolation, calls stages, identifies contradictions, validates process, and summarizes the record. The chairman never authors a finding, votes, rewrites a deterministic decision, or suppresses dissent.
