# Puls Logistika v1.7 — Block 4 final Council report

## Decision

- Status: `CLOSED FOR CLOSED SYNTHETIC DEMO / PILOT REJECTED`
- Product commit: `72a53c0bc7f08ff633ed8bbeb55a233a5857b316`
- Product branch: `council/block-4-security-privacy`
- Product PR: `https://github.com/NeSmotriNaManay/puls-logistika-v0.1/pull/5`

The chairman accepts the implementation only for the owner-only, synthetic
DEMO contour. It is not an approval to collect employee personal data, open the
site publicly, or switch the deployment into pilot mode. The Worker returns
`PILOT_NOT_READY` for unset, empty, pilot, and unknown runtime modes before D1
or the application handler can be reached.

## Implemented and verified controls

| Area | Accepted outcome |
| --- | --- |
| DEMO → pilot boundary | Exact `demo` mode is required; all other modes fail closed before bindings and handlers. |
| Request boundary | Same-origin/Fetch Metadata checks, JSON mutation contract, dedicated multipart import and body-size limit. |
| IAM | Atomic activation, bounded failed-login counter, session role/version pinning, CAS credential changes and session revocation after privilege changes. |
| QR | CSPRNG permanent QR IDs; legacy deterministic permanent IDs are revoked. |
| Privacy | Synthetic-only server guard, no DEMO photos/images, redacted meal-state reasons for operators, no raw file names in import audit. |
| Audit/export | Cursor pagination, raw metadata removal, full snapshot CSV export with a hard 5,000-event boundary, CSV-formula neutralization. |

## Verification evidence

- `npm run lint`: PASS.
- `npm test`: `57/57` PASS.
- `npm run test:e2e`: `32/32` PASS, including mobile 360 px and 390 px.
- `npm run validate:artifact`: PASS.
- `npm audit --omit=dev`: `0` known vulnerabilities.
- GitHub `Build Sites artifact`: PASS on `72a53c0`; the validated deployment
  archive is retained by GitHub Actions for seven days.
- Council configuration validation: `38 specialists, 1 chairman, 9 councils`.
- Post-implementation reviews by application security, IAM, and privacy:
  no remaining P0/P1 inside the closed synthetic DEMO contour.

## Open pilot blockers and valid vetoes

The following are not coding defects in the DEMO and deliberately remain gates
for a real pilot:

| Finding | Severity | Required evidence before a new Council decision |
| --- | --- | --- |
| RAF-IAM-401 | P0 | Corporate identity, HR Joiner/Mover/Leaver flow and deprovisioning. |
| RAF-PRIV-403 | P0 | Approved purpose, data map, lawful basis, local policies and owners for personal-data processing. |
| RAF-IAM-402 | P1 | MFA and step-up for privileged operations. |
| RAF-IAM-406 | P1 | Distributed gateway/WAF rate limiting and monitoring. |
| RAF-IAM-407 | P1 | Individual operator identities or an approved kiosk attribution policy. |
| RAF-PRIV-404 | P1 | Proven storage/localization and processor arrangements. |
| RAF-PRIV-405 | P1 | Retention/deletion and data-subject request process. |
| RAF-SEC-407 | P1 | Off-box append-only audit/SIEM, access controls and retention. |
| RAF-LEGAL-401 | P1 | Incident process, accountable owners and a tested 24/72-hour workflow. |

## Preserved dissent

- The pilot gate is containment, not evidence that a pilot is ready.
- A synthetic marker/heuristic cannot prove the absence of personal data; the
  owner-only boundary and organizational rule remain necessary.
- D1 audit is not an immutable external audit trail.
- A permanent QR remains a copyable bearer credential; a pilot needs a second
  factor, protected storage, or removal of permanent QR.
- CSP nonce/hash and full route-by-role/concurrency staging evidence remain P2
  work before any external publication.

## Delivery status

The product commit is pushed and PR #5 is open as a draft. The protected Sites
environment was configured with explicit `PULS_RUNTIME_MODE=demo`. Saving the
new Sites version was interrupted by a transport failure; publication has not
been claimed as complete and must be retried from an available Sites connector.
