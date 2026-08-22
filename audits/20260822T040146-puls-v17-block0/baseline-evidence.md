# Baseline evidence — Пульс Логистика v1.7

## Source

- Repository: `NeSmotriNaManay/puls-logistika-v0.1`
- Branch: `council/project-handover-v1.7`
- Commit: `7480163f30cfc39f13921cf435d81731191ae5b2`
- Product worktree remained clean after evidence collection.
- Data used by the application and browser checks was synthetic DEMO data only.

## Automated checks

| Check | Result | Evidence summary |
|---|---|---|
| `npm run lint` | PASS | ESLint completed without findings. |
| production build | PASS | vinext built all five environments and produced the Worker routes. |
| `npm run validate:artifact` | PASS | ESM Worker `default.fetch` and hosting manifest were present. |
| `npm run test:e2e` | PASS | 7/7 Playwright tests passed: six desktop critical-flow checks and one mobile employee-flow check. |
| `npm test` | FAIL | 33/34 tests passed. `tests/v08-worker.integration.test.mjs:159` expected 13 directory items but received 12. The isolated rerun failed identically. |

The failed Worker integration assertion is an evidence-backed baseline discrepancy. Its cause is not assumed: it may be a seed/contract drift, a stale expected value, or an implementation regression and requires diagnosis in a later accepted task.

## Browser inspection

The local DEMO was inspected at desktop width for employee, supervisor, manager and food-operator roles, plus employee mobile width `390×844`. No browser console warnings or errors were captured during these journeys.

Evidence is stored under `browser/`:

- `login.png` and `login.dom.txt`
- `employee-home.png` and `employee-home.dom.txt`
- `supervisor-home.png` and `supervisor-home.dom.txt`
- `manager-home.png` and `manager-home.dom.txt`
- `operator-home.png` and `operator-home.dom.txt`
- `employee-mobile-390x844.png` and `employee-mobile-390x844.dom.txt`

The screenshots are observational evidence, not a Council decision. Component, accessibility, operational and security conclusions remain the responsibility of the isolated specialists and later voting stages.
