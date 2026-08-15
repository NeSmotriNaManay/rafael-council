# Rafael Council

Rafael Council is a local, audit-first council of specialized AI reviewers for digital products. It routes a task to relevant roles, keeps the first review round independent, runs structured challenge and counterargument stages, records weighted votes, applies constrained veto rules, and produces machine-readable artifacts plus a Markdown report.

The repository started empty. The MVP therefore uses Python's standard library and the installed Codex CLI instead of committing to a web framework, database, or hosted model API.

## Quick start

Requirements: Python 3.11+ and, for live reviews, an authenticated `codex` executable.

```powershell
python -m rafael_council validate
python -m rafael_council plan templates/review-request.example.json
python -m rafael_council run templates/review-request.example.json --provider codex --mode full
```

For local development without installation:

```powershell
$env:PYTHONPATH = "src"
python -m rafael_council validate
```

Install an editable command if desired:

```powershell
python -m pip install -e .
rafael-council plan templates/review-request.example.json
```

Review artifacts are written to `audits/<run-id>/`; the final report is also copied to `reports/<run-id>.md`. Live runs use read-only Codex sandboxes. The runtime does not grant agents permission to modify the reviewed product.

## What is implemented

- Registry of 38 specialists plus a neutral chairman, organized into eight department councils and an adversarial bench.
- Explainable, tag-based routing with required security/legal/architecture gates.
- Eight-stage lifecycle: context, blind independent review, normalized findings, debate, counterargument, decision, implementation plan, verification contract.
- Required finding fields, P0-P4 severity, stable IDs, confidence, weighted voting, quorum, dissent, and constrained veto.
- Provider boundary with a `codex exec` adapter and an in-memory scripted provider for tests.
- Repo-local `$rafael-council` skill under `.agents/skills/rafael-council`.

The architectural rationale, complete role map, MVP boundary, and weaknesses are in [docs/architecture.md](docs/architecture.md).

## Safety and cost

A full live review performs several model calls per selected role. Start with `plan`, inspect the selected panel, and lower `--max-agents` when the decision does not justify the cost. The limit is soft: mandatory gates and uncovered requested disciplines may expand the panel. Only the explicit request and paths named in it are shared in prompts; each Codex worker can inspect the target workspace under a read-only sandbox.

Do not pass secrets or customer data. External providers, browser automation, GitHub writes, and deployment actions are not enabled by the MVP.
