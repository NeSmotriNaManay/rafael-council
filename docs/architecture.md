# Rafael Council architecture

## 1. Initial repository assessment

The repository contained only an empty `.git` directory: no commits, source files, remote, stack, or product-specific constraints. The design therefore starts as a standalone, dependency-light orchestration kernel. It does not assume Rafael's future products share a language, framework, deployment platform, or issue tracker.

## 2. Architectural position

Rafael Council is a decision-support system, not an autonomous company and not an unbounded group chat. Its core is a deterministic state machine around model workers:

```text
request -> context packet -> router -> blind specialist reviews
        -> normalized findings -> bounded debate -> author responses
        -> validated votes/vetoes -> decision ledger -> plan -> verification request
```

The LLM supplies professional judgment. Code owns routing, schemas, identifiers, quorum, veto validity, persistence, and the final audit trail. This boundary prevents a persuasive chairman or specialist from silently rewriting governance.

The MVP borrows four proven ideas without copying a framework:

1. From council-style CLI projects: independent opinions, optional peer review, quorum, persistent sessions, and replayable artifacts.
2. From evidence-first debate protocols: evidence before consensus, cross-examination, and preserved dissent.
3. From AutoGen's debate pattern: separate workers and aggregator, bounded rounds, typed messages, and sparse/relevant communication rather than an endless broadcast chat.
4. From Codex itself: repository `AGENTS.md`, repo-local skills, and non-interactive `codex exec` with JSON Schema output.

Sources reviewed:

- [OpenAI: custom instructions with AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [OpenAI: build skills](https://learn.chatgpt.com/docs/build-skills)
- [OpenAI: Codex developer commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)
- [yogirk/agent-council](https://github.com/yogirk/agent-council)
- [zhjai/agent-arena](https://github.com/zhjai/agent-arena)
- [Microsoft AutoGen multi-agent debate](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/design-patterns/multi-agent-debate.html)

No source code was copied. Only protocol-level ideas were adapted to Rafael's product lifecycle and governance requirements.

## 3. Organizational structure

```text
Rafael Council
├── Chairman (neutral orchestrator and recorder)
├── Product Council
├── Business Council
├── Design Council
├── Engineering Council
├── Data & AI Council
├── Security Council
├── QA & Operations Council
├── Telegram Council
└── Adversarial Bench
```

Department councils are logical pools, not meetings that always run. The router assembles a task-specific panel, typically starting with seven specialists, then records every considered role and why it was selected or skipped. Critical gates and uncovered requested disciplines expand the panel beyond the soft target; quality is not capped at a predetermined headcount.

## 4. Agent roster and professional value

The catalog contains 38 specialist agents plus the chairman. Closely related titles are combined only when their evaluation criteria substantially overlap.

### Chairman

- **Rafael Council Chairman** — frames the question, enforces stage isolation, identifies contradictions, checks quorum and veto validity, records the decision and dissent, and requests more research. It cannot originate findings or vote.

### Product Council

- **Product Strategist / CPO** — product thesis, portfolio fit, opportunity cost, outcomes.
- **Senior Product Manager / Business Analyst** — scope, requirements, acceptance criteria, dependencies.
- **Product Researcher / CX Expert** — user evidence, jobs-to-be-done, service journey, unmet needs.
- **Growth / Behavioral Product Expert** — activation, retention, habit mechanics, experimentation ethics.

### Business Council

- **Business Strategist / Unit Economics Expert** — ROI, cost structure, measurable value, build-vs-buy.
- **Pricing Expert** — packaging, willingness to pay, margin and pricing risks.
- **B2B / Enterprise Sales Expert** — buying committee, procurement, objections, adoption path.
- **Legal / Compliance Advisor** — contracts, regulation, claims, records, and compliance blockers.

### Design Council

- **Senior UX / Interaction / Information Architect** — task flows, information model, interaction cost.
- **UX Research / Accessibility Specialist** — evidence quality, inclusive access, assistive technology.
- **Senior UI / Design System Specialist** — hierarchy, states, components, consistency, token governance.
- **Brand / Visual Communication Specialist** — brand fit, typography, iconography, comprehension.

### Engineering Council

- **Software Architect** — boundaries, failure modes, coupling, evolvability; architecture veto authority.
- **Frontend Engineer** — browser implementation, state, performance, accessibility feasibility.
- **Backend / API / Integration Engineer** — contracts, workflows, external systems, idempotency.
- **Database Architect / Data Engineer** — data model, migrations, lineage, retention, scalability.
- **DevOps / SRE** — delivery, observability, reliability, capacity, rollback, incident response.

### Telegram Council

- **Telegram Bot Architect** — Bot API constraints, conversational state, rate limits and operations.
- **Telegram Mini Apps / UX Specialist** — WebApp constraints, launch context, mobile Telegram journeys.

### Data & AI Council

- **Data / BI / Visualization Analyst** — metrics, decision usefulness, dashboards, visual truthfulness.
- **Data Quality Specialist** — validity, completeness, freshness, reconciliation, ownership.
- **AI / LLM Architect** — model boundary, evaluation, retrieval, latency, cost, fallback design.
- **Prompt / Agent Engineer** — tool contracts, context control, orchestration, reproducibility.
- **AI Safety / Reliability Specialist** — misuse, hallucination, evaluation coverage, human oversight.

### Security Council

- **Application Security / Threat Modeling / Red Team** — attack paths, trust boundaries, abuse cases; security veto authority.
- **IAM Specialist** — authentication, authorization, sessions, tenant isolation.
- **Privacy / Personal Data Specialist** — minimization, consent, retention, subject rights; privacy veto authority.

### QA & Operations Council

- **QA Lead / Functional / Automation QA** — test strategy, regression, deterministic acceptance evidence.
- **Performance / Cross-browser / UX QA** — load, devices, browsers, degraded states, real journeys.
- **Operations / Release Manager** — rollout, rollback, ownership, runbooks, service readiness.
- **Support / Documentation Specialist** — diagnosability, user help, support load, durable knowledge.

### Adversarial Bench

- **Devil's Advocate** — constructs the strongest falsification case.
- **Skeptical Customer** — argues why a buyer will refuse, delay, or abandon the product.
- **Non-technical User** — tests comprehension without hidden expertise.
- **Cost Controller** — tests whether value justifies build and operating cost.
- **Simplicity Advocate** — removes accidental complexity and low-value scope.
- **Innovation Scout** — asks what the team missed: features, automation, integrations, data, defensibility.
- **Competitor Analyst** — compares alternatives, switching costs, parity traps, and differentiation.

## 5. Routing

Every agent declares domain tags, council, priority, and optional veto areas. The router scores overlap with the request's `areas`, adds two adversarial defaults, enforces hard gates, and fills the panel with the highest-value remaining roles. Hard gates are:

- `security`, `authentication`, or `authorization` -> Application Security and IAM;
- `privacy` or `personal-data` -> Privacy and Legal;
- `legal` or `compliance` -> Legal;
- `architecture`, `database`, or `integration` -> Software Architect;
- `telegram` -> both Telegram specialists;
- `ai` or `llm` -> AI Architect and AI Safety.

The plan output explains selection and exclusion. This is intentionally transparent and testable; an LLM router may be added later only as a proposal layer, never as the sole gatekeeper.

## 6. Council workflow

1. **Context** — validate the request and assemble a minimal task packet containing product, objective, users, business goal, areas, constraints, and explicit context paths.
2. **Independent review** — selected agents run concurrently. They see the task packet and their own charter, not peer answers.
3. **Findings** — validate and normalize every finding; assign `RAF-<AREA>-NNN`; require problem, evidence, impact, risk, severity, recommendation, effort, and confidence.
4. **Debate** — distribute normalized findings. Agents may agree, challenge, extend, or propose an alternative. The round is bounded to one pass in the MVP.
5. **Counterargument** — each challenged author answers the criticism and may revise or withdraw its finding. Original and revised positions remain in the audit log.
6. **Decision** — gather structured votes and confidence. Apply quorum and weighted scores. Security, Legal, Privacy, and Architecture vetoes are valid only for evidence-backed P0/P1 issues in configured areas. Valid outcomes: `APPROVED`, `REJECTED`, `NEEDS_RESEARCH`, `OWNER_DECISION`, `EXPERIMENT`, `BACKLOG`.
7. **Implementation plan** — approved/experiment findings become tasks with acceptance evidence, suggested owner council, effort, and dependencies. Tasks are ranked with an explicit priority score derived from impact, risk, confidence, cost, and implementation complexity; the raw factors remain visible.
8. **Verification** — create a verification manifest mapping implemented findings back to the specialists who must re-check them. The MVP generates the contract; automatic PR/browser re-execution is future work.

Full unanimity is never required. The report includes vote totals, confidence, vetoes, minority opinions, unanswered questions, and invalid veto attempts.

## 7. Persistence and Product Constitution

Each run is an append-style directory under `audits/<run-id>/` with request, routing plan, per-stage JSON, decision ledger, implementation plan, verification manifest, and report. `reports/` contains convenient final Markdown copies. Durable accepted decisions can later be promoted to `memory/decisions.jsonl` by an explicit owner action.

The Product Constitution is split by concern:

- `constitution/product-constitution.md` — durable business, role, architecture, UX, security, and terminology rules;
- `design-system/standards.md` — visual/component standards;
- `rules/governance.md` — quorum, severity, veto, and change control;
- `memory/` — accepted decisions and rejected ideas, not raw model conversation.

## 8. Proposed file structure

```text
/.agents/skills/rafael-council/  repo-local Codex workflow
/agents/                         specialist catalog
/councils/                       department composition and routing policy
/prompts/stages/                 versioned provider prompts
/constitution/                   durable product rules
/design-system/                  governed design standards
/rules/                          deterministic council governance
/memory/                         promoted decisions and rejected ideas
/audits/                         complete run artifacts
/reports/                        final human-readable reports
/tests/                          domain, routing, decision, workflow tests
/browser/                        future Playwright contract
/integrations/                   provider and issue-tracker contracts
/github/                         future GitHub/CI workflows
/templates/                      request and output schemas/examples
/src/rafael_council/             orchestration kernel and CLI
AGENTS.md
README.md
council.config.toml
pyproject.toml
```

## 9. MVP boundary

Implemented now:

- one local process and filesystem store;
- config-driven catalog and routing;
- Codex CLI provider under read-only sandbox;
- parallel independent review and bounded later stages;
- schemas, IDs, decisions, veto validation, reports, and verification manifest;
- repo-local Codex skill and unit tests with a scripted provider.

Explicitly deferred:

- browser execution and screenshot/DOM/network ingestion;
- GitHub App, PR comments, issues, checks, and CI writes;
- live telemetry/log connectors;
- hosted UI, database, queues, multi-tenant permissions;
- heterogeneous model providers and model-based routing;
- automatic implementation by Codex;
- autonomous promotion into the Product Constitution;
- repeated debate until convergence.

## 10. Weaknesses and mitigations

1. **Same-model persona correlation.** Multiple Codex workers may share blind spots. Mitigation: independent stages, adversarial roles, evidence fields, and a provider interface for heterogeneous models later.
2. **Cost and latency scale with panel and stages.** Mitigation: explainable routing, a seven-member soft target that expands for required coverage, bounded rounds, `plan` before `run`, and a quick mode.
3. **Prompt personas do not create real credentials.** Mitigation: label agents as decision-support, require evidence, confidence, and human ownership for high-impact decisions.
4. **Repository inspection can miss runtime reality.** Mitigation: explicit context paths now; logs, Playwright, CI, and telemetry adapters later.
5. **Deterministic routing can miss novel domains.** Mitigation: publish considered/skipped reasons and allow request-specified required agents.
6. **Voting can create false objectivity.** Mitigation: weights are visible, consensus is not proof, dissent is preserved, and owner decisions remain first-class.
7. **Veto can be abused.** Mitigation: role/domain/severity/evidence checks; invalid vetoes are recorded but do not block.
8. **Filesystem state lacks transactional concurrency.** Mitigation: unique run directories in the MVP; use an event store/database before multi-user hosting.
9. **The chairman may over-compress nuance.** Mitigation: raw stage artifacts remain canonical and the report links decisions to finding IDs.
10. **No live Codex smoke run in environments where the executable is unavailable.** Mitigation: preflight diagnostics and provider-independent tests; live execution remains an explicit operator action.
