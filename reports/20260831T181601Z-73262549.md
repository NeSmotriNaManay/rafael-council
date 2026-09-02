# Rafael Council report: Private Cloudflare DEMO perimeter

- Run: `20260831T181601Z-73262549`
- Product: Puls Logistika
- Objective: Review a separate hosting authentication gate before deployment
- Business goal: Test mobile PWA without a payment method or exposing demo operations anonymously
- Areas: security, iam, qa, architecture
- Panel: devils-advocate, simplicity-advocate, software-architect, application-security, iam-specialist, privacy-specialist, ai-safety-specialist, qa-lead

## Chairman summary

All 15 decisions reached quorum with full participation: 10 APPROVED, 3 BACKLOG, 1 NEEDS_RESEARCH and 1 REJECTED. The main pattern is consolidated perimeter verification, bounded iPhone acceptance and explicit cache policy, with logout deferred as P3. Highest risks are the P1 generated-artifact assurance gap and unresolved routing readiness; P2 concerns cover cache retention and mobile recovery. No deployed bypass, operational-data disclosure or warehouse-permission bypass was demonstrated. Approval of findings does not authorize deployment.

## Findings and decisions

### RAF-ARCHIT-001 — P1 — REJECTED

- Area: architecture
- Agent: devils-advocate
- Problem: Подготовленная конфигурация сама по себе не предоставляет адрес для тестирования на iPhone.
- Evidence: scripts/prepare-cloudflare-private.mjs:19 отключает workers_dev и preview_urls.; scripts/prepare-cloudflare-private.mjs:14–24 не задаёт routes или custom domain.; Отсутствующий факт: в разрешённом контексте не указан отдельно настроенный маршрут и способ его получения без дополнительных затрат.
- Impact: Можно успешно подготовить и загрузить Worker, но не получить доступное владельцу демо.
- Risk: Ручное включение маршрута в последний момент создаёт непроверенную конфигурацию периметра.
- Recommendation: До развёртывания определить конкретный HTTPS-адрес и бесплатный для владельца способ подключения. Критерий приёмки: адрес доступен с iPhone, а без ключа страницы, API и статические файлы закрыты. Если маршрут управляется отдельно, представить его конфигурацию как проверяемое свидетельство.
- Estimated effort: 1–3 часа при наличии подходящего адреса
- Confidence: 0.97
- Scores (impact/risk/cost/complexity): 4/3/2/2
- Participation: 100%
- Vote scores: {'APPROVED': 3.92, 'OWNER_DECISION': 3.91}
- Valid vetoes: software-architect
- Invalid vetoes: none
- Dissenting votes: 8
- Priority score: 1.6975

### RAF-QA-001 — P1 — APPROVED

- Area: qa
- Agent: devils-advocate
- Problem: Unit-тесты проверяют функцию шлюза, но не механизм, от которого зависит отсутствие обхода через статические файлы.
- Evidence: tests/private-demo-gate.test.mjs:13–15 заменяет ASSETS и приложение заглушками.; tests/private-demo-gate.test.mjs:26–32 напрямую вызывает worker.fetch.; scripts/prepare-cloudflare-private.mjs:20 задаёт критически важный run_worker_first.; deploy/private-demo-gate.mjs:83–84 прямо отмечает риск обхода при asset-first routing.
- Impact: Зелёные тесты не подтверждают, что опубликованные файлы и приложение действительно проходят через шлюз.
- Risk: Ошибочный entry point, другая конфигурация публикации или альтернативный адрес могут оставить приложение доступным анонимно.
- Recommendation: Добавить интеграционную проверку собранного private-entry с фактической конфигурацией и smoke-проверку каждого назначенного адреса. Критерий: без cookie недоступны существующий статический файл, SW, HTML и API; после входа доступны ожидаемые ресурсы; после ротации старый cookie отвергается. Отдельно подтвердить установку, запуск и повторный вход после истечения сессии в PWA на iPhone.
- Estimated effort: 0,5–1 день
- Confidence: 0.99
- Scores (impact/risk/cost/complexity): 5/4/2/3
- Participation: 100%
- Vote scores: {'APPROVED': 7.92}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 1.7820

### RAF-SECURI-001 — P2 — APPROVED

- Area: security
- Agent: devils-advocate
- Problem: Отзыв доступа на сервере не закрывает уже сохранённые PWA-ресурсы.
- Evidence: public/sw.js:35–40 возвращает статические файлы из Cache Storage без обращения к шлюзу.; public/sw.js:30–31 использует сохранённую offline.html при отсутствии сети.; deploy/private-demo-gate.mjs:78 проверяет срок и ключ только при серверном запросе.; tests/private-demo-gate.test.mjs:54–57 проверяет ротацию и истечение только прямыми запросами.
- Impact: После истечения сессии или ротации ключа на ранее авторизованном устройстве сохраняется доступ к кэшированным ресурсам.
- Risk: Владелец может ошибочно считать отзыв cookie полным закрытием демо. Наличие операционных данных в этих ресурсах не установлено; кэширование API в указанном SW исключено.
- Recommendation: Явно определить, допускается ли сохранение оболочки демо после отзыва. Проверить содержимое итоговых кэшируемых ресурсов на данные и добавить сценарий «вход → кэширование → отзыв → offline». Если нужен полный локальный выход, предусмотреть очистку кэшей и объяснить ограничения удалённого отзыва на отключённом устройстве.
- Estimated effort: 0,5 дня
- Confidence: 0.98
- Scores (impact/risk/cost/complexity): 2/2/2/2
- Participation: 100%
- Vote scores: {'APPROVED': 7.84}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 0.9800

### RAF-DEPLOY-001 — P2 — APPROVED

- Area: deployment-workflow
- Agent: simplicity-advocate
- Problem: The generated configuration leaves the owner with an unresolved routing step, despite the objective being straightforward iPhone access.
- Evidence: scripts/prepare-cloudflare-private.mjs:19 disables workers_dev and preview_urls.; scripts/prepare-cloudflare-private.mjs:14–24 supplies no route or custom domain.; Missing fact: the named context does not establish an approved HTTPS hostname or how it will be attached without additional expense.
- Impact: The owner cannot complete mobile testing using this generated configuration alone and must discover additional deployment steps.
- Risk: Manual troubleshooting can produce configuration drift or accidental use of the ordinary application entry instead of the gated entry.
- Recommendation: Choose one approved routing path and provide one short, repeatable deployment procedure. Acceptance criteria: the owner can reach the gated DEMO on iPhone, the route targets private-entry.mjs, anonymous application requests are denied, and no payment method is required. Keep routes disabled until that path is explicitly approved.
- Estimated effort: Small once hostname availability is established; otherwise unresolved.
- Confidence: 0.95
- Scores (impact/risk/cost/complexity): 4/3/2/2
- Participation: 100%
- Vote scores: {'APPROVED': 7.91}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 1.6625

### RAF-VALIDA-001 — P2 — APPROVED

- Area: validation-scope-and-maintenance
- Agent: simplicity-advocate
- Problem: Tests validate the custom cookie mechanism but leave the composed application and actual mobile journey unproven.
- Evidence: tests/private-demo-gate.test.mjs:13 mocks every asset lookup as a successful response.; tests/private-demo-gate.test.mjs:49–50 checks an API and an icon, but not an authenticated page whose asset lookup returns 404.; deploy/private-demo-gate.mjs:85–89 introduces asset-first routing inside the gate before application dispatch.; public/sw.js:10–11 installs cached assets; lines 35–40 subsequently serve selected assets from cache.; All four tests passed under node --test tests/private-demo-gate.test.mjs; no iPhone or generated-entry execution evidence was supplied.
- Impact: A passing test suite does not yet establish that the owner can open, install, and reopen the PWA through this extra authentication layer.
- Risk: The team may spend time expanding authentication internals while discovering integration problems only during the intended mobile test.
- Recommendation: Add an asset-404-to-application test and perform one bounded iPhone smoke journey: unlock, open a warehouse page, install, reopen, and recover after gate expiry. Acceptance criteria: pages reach the application, static assets load, and reauthentication restores usable navigation. Avoid adding session stores, account management, or broader IAM features for this single-owner DEMO.
- Estimated effort: Half a day, assuming an approved reachable deployment.
- Confidence: 0.92
- Scores (impact/risk/cost/complexity): 4/3/2/2
- Participation: 100%
- Vote scores: {'APPROVED': 7.83}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 1.6100

### RAF-ARCHIT-002 — P2 — NEEDS_RESEARCH

- Area: architecture-deployment-bindings
- Agent: software-architect
- Problem: The private deployment configuration omits IMAGES, although the application image optimizer requires it.
- Evidence: scripts/prepare-cloudflare-private.mjs:14–24 constructs a new configuration with ASSETS and DB but no IMAGES binding.; worker/index.ts:90–95 handles /_vinext/image and calls env.IMAGES.input(body).
- Impact: Image requests that reach transformation will fail, potentially breaking mobile screens. Whether current screens request optimized images is not established by the allowed context.
- Risk: The separate hosting configuration can silently diverge from the application's runtime dependencies.
- Recommendation: Explicitly reconcile application bindings with the private configuration. Either provide an approved free-compatible image path or disable optimization for this DEMO. Acceptance: an authenticated request for an actual supported image returns an image without an undefined-binding error. Do not add paid infrastructure implicitly.
- Estimated effort: 0.5–1 day
- Confidence: 0.97
- Scores (impact/risk/cost/complexity): 2/3/2/2
- Participation: 100%
- Vote scores: {'NEEDS_RESEARCH': 7.76}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 1.2125

### RAF-ARCHIT-003 — P2 — APPROVED

- Area: architecture-perimeter-integration-verification
- Agent: software-architect
- Problem: The tests verify the wrapper in isolation but cannot establish that the deployed entry point and static asset routing enforce the perimeter.
- Evidence: tests/private-demo-gate.test.mjs:13–15 substitutes both ASSETS and the application with trivial responses.; scripts/prepare-cloudflare-private.mjs:12 generates a separate entry point; lines 16–20 select it and configure worker-first routing.; deploy/private-demo-gate.mjs:85–89 relies on asset 404 responses to fall through to the application; the tests never exercise that branch.; node --test tests/private-demo-gate.test.mjs: four tests passed.
- Impact: The owner could encounter broken application navigation despite passing tests; incorrect deployment wiring could invalidate the claimed anonymous-access boundary.
- Risk: The most consequential guarantee depends on configuration and runtime integration outside the tested boundary. No bypass was demonstrated.
- Recommendation: Add a deployment-artifact integration check using the generated private configuration and real asset directory. Acceptance: anonymous HTML, API, manifest and SW requests never return protected content; authenticated assets succeed; missing assets reach the application; key rotation rejects an existing session. Verify expiry and re-entry in an installed iPhone PWA before approving deployment.
- Estimated effort: 1–2 days
- Confidence: 0.99
- Scores (impact/risk/cost/complexity): 4/3/2/3
- Participation: 100%
- Vote scores: {'APPROVED': 7.92}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 1.3860

### RAF-SECURI-002 — P2 — APPROVED

- Area: security-cache-boundary
- Agent: application-security
- Problem: Authenticated responses do not receive a perimeter cache policy, and the service worker serves cached assets without checking whether perimeter access has expired or been revoked.
- Evidence: deploy/private-demo-gate.mjs:85-89 returns asset and application responses unchanged; no-store is applied only to responses created by the gate.; public/sw.js:35-43 serves cached static resources before making a network request, without checking the perimeter session.; public/sw.js:30-31 serves the cached offline page on network failure.; A local synthetic downstream-response probe confirmed that an authenticated HTML response with Cache-Control: public, max-age=3600 passes through unchanged. Actual application HTML caching was not established.; tests/private-demo-gate.test.mjs:24-32 verifies no-store only on anonymous rejection responses.
- Impact: Previously admitted browser profiles can continue reading cached assets after access expires or secrets rotate. Protected HTML could also remain readable if downstream responses permit caching. Exposure of operational records through this path is not demonstrated.
- Risk: The server-side session boundary does not consistently govern locally retained content. Relevant especially to the owner's installed iPhone PWA or a shared device.
- Recommendation: Apply an explicit private/no-store policy to protected HTML and data responses. Define which static assets may intentionally remain available offline, then align service-worker caching with that policy. Acceptance: browser tests verify expired and rotated sessions cannot retrieve protected pages or records from caches, while documenting any permitted offline shell.
- Estimated effort: 1–2 engineer-days including browser verification
- Confidence: 0.96
- Scores (impact/risk/cost/complexity): 2/2/2/2
- Participation: 100%
- Vote scores: {'APPROVED': 7.72}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 0.9600

### RAF-AUTHEN-001 — P2 — BACKLOG

- Area: authentication-session-termination
- Agent: application-security
- Problem: The hosting gate issues a 12-hour bearer session but provides no way to terminate it from the browser.
- Evidence: deploy/private-demo-gate.mjs:4 sets a 12-hour TTL.; deploy/private-demo-gate.mjs:56-74 implements only the access form and session issuance.; deploy/private-demo-gate.mjs:75-89 accepts a valid cookie without a logout or individual revocation branch.; tests/private-demo-gate.test.mjs:54-57 confirms global secret rotation and expiration invalidate sessions; browser logout is not tested.
- Impact: After testing, the owner cannot explicitly close perimeter access on the device. Someone using the same unlocked browser profile can retain access until expiration or global secret rotation. Separate warehouse permissions still apply.
- Risk: Session persistence creates an avoidable exposure window on lost, borrowed, or shared devices. Clearing a cookie alone would not revoke an already copied bearer token.
- Recommendation: Add a same-origin POST logout endpoint that expires the __Host cookie and a visible perimeter exit control. Document global secret rotation for suspected token theft; add individual revocation only if that threat is in scope. Acceptance: after logout, subsequent network requests to pages, API, and assets fail perimeter authentication.
- Estimated effort: 0.5–1 engineer-day
- Confidence: 0.98
- Scores (impact/risk/cost/complexity): 2/2/2/2
- Participation: 100%
- Vote scores: {'BACKLOG': 7.81}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 0.9800

### RAF-HOSTIN-001 — P2 — BACKLOG

- Area: hosting-session-lifecycle
- Agent: iam-specialist
- Problem: The gate issues a 12-hour session but provides no explicit way for the owner to lock the demo again on the device. Warehouse logout cannot be assumed to terminate this separate hosting session.
- Evidence: deploy/private-demo-gate.mjs:4 sets a 12-hour TTL; line 73 issues the persistent HttpOnly cookie.; deploy/private-demo-gate.mjs:56-89 handles access and cookie verification but provides no logout or cookie-clearing route.; An in-memory probe with a synthetic cookie showed /_preview/logout falling through to the application stub without Set-Cookie; the same cookie subsequently accessed /api/readiness.; tests/private-demo-gate.test.mjs:42-57 tests expiry and global secret rotation, but not explicit logout.
- Impact: Someone subsequently using the owner's unlocked browser or PWA can retain access through the hosting perimeter until expiry. Warehouse authorization remains a separate boundary; this does not establish a warehouse permission bypass.
- Risk: The owner may believe testing or application logout has closed access while the outer session remains usable.
- Recommendation: Add a visible 'Lock demo' action backed by a same-origin POST endpoint that expires the hosting cookie with matching attributes. Acceptance criteria: locking clears browser access, subsequent protected requests are denied, and cross-origin lock requests are rejected. Document that clearing a cookie does not revoke a stolen copy; secret rotation currently provides global revocation. This is the reviewer's recommendation, not Council consensus.
- Estimated effort: Small: approximately half a day including tests and device verification.
- Confidence: 0.96
- Scores (impact/risk/cost/complexity): 2/2/1/2
- Participation: 100%
- Vote scores: {'BACKLOG': 7.79}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 1.2800

### RAF-PRIVAC-001 — P3 — BACKLOG

- Area: privacy-session-deletion
- Agent: privacy-specialist
- Problem: The hosting gate provides no explicit way to end its persistent session when the owner finishes testing.
- Evidence: deploy/private-demo-gate.mjs:4 defines a 12-hour lifetime; line 73 issues a persistent HttpOnly cookie.; deploy/private-demo-gate.mjs:56–89 provides access and verification handling but no gate logout or cookie deletion.; tests/private-demo-gate.test.mjs:42–57 verifies expiry and global key rotation, but not user-initiated session termination.
- Impact: The owner cannot explicitly close the hosting perimeter before handing over the iPhone without clearing site data or rotating secrets. Warehouse authorization remains separate; exposure of real warehouse personal data is not demonstrated.
- Risk: Residual device access lasts beyond the intended testing session. Consequences are limited under the single-owner, synthetic-data constraint.
- Recommendation: Add an explicit gate logout that expires the cookie with matching attributes. Acceptance: after logout, subsequent network requests to protected pages, assets and APIs fail gate authentication. Document that browser logout does not revoke copied cookies or erase cached static assets.
- Estimated effort: Small: approximately half a day including focused tests.
- Confidence: 0.97
- Scores (impact/risk/cost/complexity): 2/2/1/1
- Participation: 100%
- Vote scores: {'BACKLOG': 7.7}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 1.9400

### RAF-EVALUA-001 — P1 — APPROVED

- Area: evaluation-coverage-and-failure-containment
- Agent: ai-safety-specialist
- Problem: The tests exercise the wrapper with stubs, not the generated deployment entry or real application. Passing them cannot establish that every deployed request traverses the gate or that warehouse authorization remains independent.
- Evidence: tests/private-demo-gate.test.mjs:13–15 replaces assets and the application with unconditional success responses.; scripts/prepare-cloudflare-private.mjs:12 generates a separate entry point; lines 19–20 configure routing and worker-first assets.; worker/index.ts:74–83 contains additional application boundaries that the gate tests never execute.; node --test tests/private-demo-gate.test.mjs: 4 passed, 0 failed.
- Impact: The owner could approve deployment based on green tests while routing, application authorization, or installed-PWA behavior remains unverified.
- Risk: An integration mistake could defeat the intended perimeter or prevent the mobile demonstration. No deployed bypass was demonstrated.
- Recommendation: Before deployment approval, test the generated artifact in a local Worker runtime with real asset routing and application boundaries. Acceptance criteria: anonymous page/API/asset/SW requests are denied; a valid perimeter cookie without warehouse authentication cannot authorize protected operations; missing secrets and both secret rotations fail closed. Record an iPhone Safari and installed-PWA check covering unlock, restart, expiry, and recovery.
- Estimated effort: 1–2 days
- Confidence: 0.98
- Scores (impact/risk/cost/complexity): 4/4/2/3
- Participation: 100%
- Vote scores: {'APPROVED': 7.91}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 1.5680

### RAF-REVOCA-001 — P2 — APPROVED

- Area: revocation-and-offline-failure-containment
- Agent: ai-safety-specialist
- Problem: Previously cached static resources remain available after perimeter-session expiry or secret rotation. The current tests validate server rejection only, leaving the practical limits of revocation unspecified.
- Evidence: public/sw.js:10–12 precaches offline assets.; public/sw.js:30–31 serves cached offline HTML when navigation fails.; public/sw.js:35–40 serves cached static resources without contacting the gate.; deploy/private-demo-gate.mjs:78 validates expiry and rotated secrets only for requests reaching the server.; tests/private-demo-gate.test.mjs:54–57 checks rotation and expiry without a browser cache or service worker.
- Impact: The owner may interpret revocation as removing all local demo access, while the installed PWA can still display its offline shell and cached assets.
- Risk: Revocation provides narrower containment than an unqualified 'all assets protected' claim. This scope does not show cached API responses or warehouse operational records.
- Recommendation: Document that revocation blocks subsequent server access but cannot recall downloaded content. Acceptance criteria: warm-cache tests after expiry and rotation confirm that no operational records or authenticated pages are available offline, protected API calls fail, and reconnecting provides a clear route to unlock again. Restrict caching further if offline shell access is unacceptable.
- Estimated effort: 0.5–1 day
- Confidence: 0.97
- Scores (impact/risk/cost/complexity): 2/2/2/2
- Participation: 100%
- Vote scores: {'APPROVED': 7.87}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 0.9700

### RAF-DEPLOY-002 — P1 — APPROVED

- Area: deployment-integration-and-regression-coverage
- Agent: qa-lead
- Problem: The tests exercise the wrapper with stubs, not the generated entry point and deployment configuration. Consequently, passing tests cannot establish that the deployed application is actually behind the gate or that warehouse authentication remains independent.
- Evidence: tests/private-demo-gate.test.mjs:13-15 substitutes constant responses for both ASSETS and the application.; scripts/prepare-cloudflare-private.mjs:10-25 creates a separate entry point and config, including run_worker_first, but the supplied tests never execute or inspect this preparation.; deploy/private-demo-gate.mjs:85-89 depends on asset 404 fallback to reach application routes; the supplied ASSETS stub always returns 200.; worker/index.ts:74-88 contains additional runtime and mutation boundaries absent from the wrapper tests.; Executed node --test tests/private-demo-gate.test.mjs: 4 passed, 0 failed.
- Impact: The owner could deploy an incorrectly wired perimeter or encounter broken application routes despite green unit tests.
- Risk: False confidence at the deployment boundary; actual exposure is not demonstrated by the reviewed evidence.
- Recommendation: Add an isolated generated-artifact integration test using synthetic identifiers and secrets. Acceptance: generated main wraps the actual application; worker-first routing is enabled; anonymous HTML, API, HEAD and static requests never reach protected handlers; authenticated assets resolve and asset 404s reach application routes; a gate cookie alone does not authorize warehouse operations. Retain existing unit tests. No change to warehouse permissions is required.
- Estimated effort: 1–2 days
- Confidence: 0.98
- Scores (impact/risk/cost/complexity): 5/4/3/3
- Participation: 100%
- Vote scores: {'APPROVED': 7.92}
- Valid vetoes: none
- Invalid vetoes: software-architect, application-security, iam-specialist
- Dissenting votes: 0
- Priority score: 1.4700

### RAF-IPHONE-001 — P2 — APPROVED

- Area: iphone-pwa-lifecycle-and-revocation-acceptance
- Agent: qa-lead
- Problem: The intended mobile PWA journey has no browser evidence in the supplied tests. Server rejection after expiry or rotation is tested, but previously cached resources can be served without consulting the gate; the expected scope of revocation is unspecified.
- Evidence: tests/private-demo-gate.test.mjs:43-57 manually copies Set-Cookie into Request headers; this does not test browser cookie storage, installation or standalone relaunch.; public/sw.js:10-11 precaches offline resources, and public/sw.js:35-43 serves matching cached resources before fetching.; public/sw.js:30-31 serves a cached offline page on navigation network failure.; deploy/private-demo-gate.mjs:78 checks expiry and rotation only for requests reaching the worker.; Missing fact: observed iPhone Safari and installed-PWA behavior after gate expiry, secret rotation and offline relaunch.
- Impact: The primary user journey may fail after installation or expiry, and the team may promise stronger revocation behavior than the client cache provides.
- Risk: Cached static content surviving revocation is established by code; exposure of operational data through those assets is not established. API requests are excluded from this service-worker cache.
- Recommendation: Define permitted offline content and revocation expectations, then record an iPhone acceptance run covering unlock, separate warehouse login, installation, standalone relaunch, expiry, rotation, offline mode and recovery. Add deterministic service-worker tests for cache hits after revocation. Acceptance: protected operations always require both applicable gates, re-entry works after expiry, and offline content stays within the explicitly approved synthetic shell.
- Estimated effort: 1–2 days, with an iPhone available
- Confidence: 0.96
- Scores (impact/risk/cost/complexity): 4/3/3/3
- Participation: 100%
- Vote scores: {'APPROVED': 7.87}
- Valid vetoes: none
- Invalid vetoes: none
- Dissenting votes: 0
- Priority score: 1.1200

## Implementation plan

### TASK-001 — RAF-QA-001

- Owner council: adversarial
- Action: Добавить интеграционную проверку собранного private-entry с фактической конфигурацией и smoke-проверку каждого назначенного адреса. Критерий: без cookie недоступны существующий статический файл, SW, HTML и API; после входа доступны ожидаемые ресурсы; после ротации старый cookie отвергается. Отдельно подтвердить установку, запуск и повторный вход после истечения сессии в PWA на iPhone.
- Effort: 0,5–1 день
- Priority score: 1.7820
- Acceptance evidence: Reproduce evidence for RAF-QA-001 and show the stated risk is removed or bounded.

### TASK-003 — RAF-DEPLOY-001

- Owner council: adversarial
- Action: Choose one approved routing path and provide one short, repeatable deployment procedure. Acceptance criteria: the owner can reach the gated DEMO on iPhone, the route targets private-entry.mjs, anonymous application requests are denied, and no payment method is required. Keep routes disabled until that path is explicitly approved.
- Effort: Small once hostname availability is established; otherwise unresolved.
- Priority score: 1.6625
- Acceptance evidence: Reproduce evidence for RAF-DEPLOY-001 and show the stated risk is removed or bounded.

### TASK-004 — RAF-VALIDA-001

- Owner council: adversarial
- Action: Add an asset-404-to-application test and perform one bounded iPhone smoke journey: unlock, open a warehouse page, install, reopen, and recover after gate expiry. Acceptance criteria: pages reach the application, static assets load, and reauthentication restores usable navigation. Avoid adding session stores, account management, or broader IAM features for this single-owner DEMO.
- Effort: Half a day, assuming an approved reachable deployment.
- Priority score: 1.6100
- Acceptance evidence: Reproduce evidence for RAF-VALIDA-001 and show the stated risk is removed or bounded.

### TASK-007 — RAF-EVALUA-001

- Owner council: data-ai
- Action: Before deployment approval, test the generated artifact in a local Worker runtime with real asset routing and application boundaries. Acceptance criteria: anonymous page/API/asset/SW requests are denied; a valid perimeter cookie without warehouse authentication cannot authorize protected operations; missing secrets and both secret rotations fail closed. Record an iPhone Safari and installed-PWA check covering unlock, restart, expiry, and recovery.
- Effort: 1–2 days
- Priority score: 1.5680
- Acceptance evidence: Reproduce evidence for RAF-EVALUA-001 and show the stated risk is removed or bounded.

### TASK-009 — RAF-DEPLOY-002

- Owner council: qa-operations
- Action: Add an isolated generated-artifact integration test using synthetic identifiers and secrets. Acceptance: generated main wraps the actual application; worker-first routing is enabled; anonymous HTML, API, HEAD and static requests never reach protected handlers; authenticated assets resolve and asset 404s reach application routes; a gate cookie alone does not authorize warehouse operations. Retain existing unit tests. No change to warehouse permissions is required.
- Effort: 1–2 days
- Priority score: 1.4700
- Acceptance evidence: Reproduce evidence for RAF-DEPLOY-002 and show the stated risk is removed or bounded.

### TASK-005 — RAF-ARCHIT-003

- Owner council: engineering
- Action: Add a deployment-artifact integration check using the generated private configuration and real asset directory. Acceptance: anonymous HTML, API, manifest and SW requests never return protected content; authenticated assets succeed; missing assets reach the application; key rotation rejects an existing session. Verify expiry and re-entry in an installed iPhone PWA before approving deployment.
- Effort: 1–2 days
- Priority score: 1.3860
- Acceptance evidence: Reproduce evidence for RAF-ARCHIT-003 and show the stated risk is removed or bounded.

### TASK-010 — RAF-IPHONE-001

- Owner council: qa-operations
- Action: Define permitted offline content and revocation expectations, then record an iPhone acceptance run covering unlock, separate warehouse login, installation, standalone relaunch, expiry, rotation, offline mode and recovery. Add deterministic service-worker tests for cache hits after revocation. Acceptance: protected operations always require both applicable gates, re-entry works after expiry, and offline content stays within the explicitly approved synthetic shell.
- Effort: 1–2 days, with an iPhone available
- Priority score: 1.1200
- Acceptance evidence: Reproduce evidence for RAF-IPHONE-001 and show the stated risk is removed or bounded.

### TASK-002 — RAF-SECURI-001

- Owner council: adversarial
- Action: Явно определить, допускается ли сохранение оболочки демо после отзыва. Проверить содержимое итоговых кэшируемых ресурсов на данные и добавить сценарий «вход → кэширование → отзыв → offline». Если нужен полный локальный выход, предусмотреть очистку кэшей и объяснить ограничения удалённого отзыва на отключённом устройстве.
- Effort: 0,5 дня
- Priority score: 0.9800
- Acceptance evidence: Reproduce evidence for RAF-SECURI-001 and show the stated risk is removed or bounded.

### TASK-008 — RAF-REVOCA-001

- Owner council: data-ai
- Action: Document that revocation blocks subsequent server access but cannot recall downloaded content. Acceptance criteria: warm-cache tests after expiry and rotation confirm that no operational records or authenticated pages are available offline, protected API calls fail, and reconnecting provides a clear route to unlock again. Restrict caching further if offline shell access is unacceptable.
- Effort: 0.5–1 day
- Priority score: 0.9700
- Acceptance evidence: Reproduce evidence for RAF-REVOCA-001 and show the stated risk is removed or bounded.

### TASK-006 — RAF-SECURI-002

- Owner council: security
- Action: Apply an explicit private/no-store policy to protected HTML and data responses. Define which static assets may intentionally remain available offline, then align service-worker caching with that policy. Acceptance: browser tests verify expired and rotated sessions cannot retrieve protected pages or records from caches, while documenting any permitted offline shell.
- Effort: 1–2 engineer-days including browser verification
- Priority score: 0.9600
- Acceptance evidence: Reproduce evidence for RAF-SECURI-002 and show the stated risk is removed or bounded.

## Innovation review

- **devils-advocate**: Автоматизировать единый preflight: конфигурация шлюза, маршруты, анонимные проверки и проверка отзыва — это уменьшит ручные ошибки при повторной публикации.
- **devils-advocate**: Определить измеримый результат мобильного теста: какие операции владелец должен выполнить, сколько времени они занимают и какие ошибки предотвращаются.
- **devils-advocate**: Предусмотреть понятное восстановление доступа после 12 часов в установленной PWA, чтобы отдельный шлюз не мешал проверке основного продукта.
- **simplicity-advocate**: Automate validation that the generated configuration still uses the gated entry and worker-first assets; this reduces manual deployment mistakes without adding runtime infrastructure.
- **simplicity-advocate**: Define success as time to the first successful iPhone PWA test and successful repeat access, rather than additional perimeter features.
- **simplicity-advocate**: Treat this gate as testing infrastructure. The named context provides no evidence of willingness to pay, product differentiation, saved warehouse work, or defensibility; validate those through warehouse journeys before expanding scope.
- **simplicity-advocate**: Explicitly decide whether cached icons, offline content, and static bundles may remain available after gate expiry. Do not add cache-purge machinery unless the DEMO requirement needs it.
- **software-architect**: Automate validation that every private build retains the wrapper entry point, worker-first routing, required bindings and disabled unintended endpoints.
- **software-architect**: Define the offline boundary explicitly: public/sw.js:35–40 serves cached static resources without contacting the gate. This does not demonstrate cached warehouse operations, but session revocation cannot remove those existing local copies.
- **software-architect**: Measure the actual benefit through successful iPhone installation, QR/camera operation and recovery after gate expiry. The supplied context supports a testing-enablement goal, not willingness to pay or product defensibility.
- **application-security**: Automate an anonymous perimeter smoke test against every deployment hostname and representative page, API, static asset, and service-worker URL; this reduces manual checks and routing mistakes.
- **application-security**: Provide a credential-safe access-key generation and rotation procedure. The inspected code validates format but cannot establish that either secret was generated randomly.
- **application-security**: Measure the security value as successful private mobile test sessions, zero anonymous operational access, and time needed to terminate access. These files provide no evidence of willingness to pay, product differentiation, or defensibility; the hosting gate itself does not establish those benefits.
- **iam-specialist**: Automate a deployment-level anonymous-access probe covering HTML, APIs, readiness, static assets, service worker, and every reachable hostname; this reduces manual verification and routing mistakes.
- **iam-specialist**: Exercise the full iPhone journey: unlock in Safari, install and launch the PWA, expire or rotate the session, and lock the demo. Cookie continuity across those contexts is not established by the supplied tests.
- **iam-specialist**: Define a measurable benefit for this perimeter: private mobile testing without recurring fees or warehouse-permission changes. The supplied context does not establish customer willingness to pay or defensibility, and this gate alone should not be presented as either.
- **privacy-specialist**: Define a small DEMO data lifecycle: synthetic fixture verification, end-of-test database reset, and instructions for removing Safari/PWA site data.
- **privacy-specialist**: Document actual hosting metadata processing and retention. Disabling Worker observability does not establish what other platform facilities retain; verify this without collecting additional visitor identifiers.
- **privacy-specialist**: Measure value through successful private iPhone testing and avoided manual setup, without adding analytics or identity collection. This perimeter alone provides no evidence of willingness to pay or product defensibility.
- **ai-safety-specialist**: Automate a repeatable perimeter acceptance check against the generated artifact, reducing manual verification and preventing green unit tests from being mistaken for deployment approval.
- **ai-safety-specialist**: Define an owner recovery procedure for lost access and suspected key disclosure, with verification that rotation invalidates existing online sessions.
- **ai-safety-specialist**: Measure the gate's value through time to first successful iPhone PWA launch, reauthentication failures, and avoided anonymous exposure. The named files provide no evidence of willingness to pay, differentiation, or product defensibility; those claims require user research.
- **qa-lead**: Automate a repeatable perimeter smoke test to reduce manual checks after each build; report protected paths tested and unintended handler calls.
- **qa-lead**: Measure the actual DEMO benefit: time from opening the link to a usable installed PWA, re-entry time after expiry, and successful completion without anonymous operational access.
- **qa-lead**: Add explicit tests for malformed secrets, unsupported login methods, HEAD routing and chunked oversized bodies; current assertions cover only a subset of these branches.

## Research questions

- **devils-advocate**: Какой конкретно HTTPS-адрес будет использован и подтверждено ли отсутствие необходимости платного подключения?
- **devils-advocate**: Должен ли периметр защищать только сетевые операции или также скрывать локально сохранённую оболочку после отзыва?
- **devils-advocate**: Какая мобильная операция оправдывает публикацию вместо локального тестирования и по какому критерию эксперимент считается успешным?
- **devils-advocate**: Для самого продукта отсутствуют доказательства уникальности, готовности платить и стоимости замены: какие измеримые потери склада он уменьшает и почему существующего инструмента недостаточно?
- **simplicity-advocate**: Which approved HTTPS hostname will serve this configuration, and is it already available without a payment method?
- **simplicity-advocate**: What measurable warehouse task or prevented error will the iPhone test validate beyond successful PWA installation?
- **simplicity-advocate**: Has the owner tested gate expiry and reauthentication from the installed iPhone PWA?
- **software-architect**: What approved HTTPS ingress will reach this Worker? The generated configuration disables workers.dev and preview URLs and declares no route or custom domain; the supplied context does not establish a reachable, no-payment endpoint.
- **software-architect**: Do current DEMO screens use /_vinext/image, and what image-processing behavior is permitted under the no-paid-services constraint?
- **software-architect**: When the hosting session expires during a warehouse workflow, must the installed PWA preserve the current screen and unsaved work? The supplied files do not establish the recovery journey.
- **application-security**: Which exact hostname and route will serve the demo? The preparation script disables workers.dev and preview URLs but defines no public route; live routing evidence is needed to verify both reachability and absence of an ungated alternate origin.
- **application-security**: Is retaining icons, JavaScript bundles, and the offline shell after perimeter revocation acceptable? Confirm that bundled assets contain no operational fixtures intended to remain private.
- **application-security**: What procedure guarantees independently generated random access and signing secrets without exposing their values to reviewers or logs?
- **application-security**: Must warehouse logout also close hosting access, or should these remain separate user actions?
- **application-security**: What availability protection exists for anonymous request floods on the free deployment? None is shown in the named files; high-entropy keys address guessing, not resource exhaustion.
- **iam-specialist**: What intended hostname and deployed routing evidence will demonstrate that every externally reachable entry point uses private-entry.mjs? The preparation script disables workers.dev and preview URLs, but no live routing evidence was supplied.
- **iam-specialist**: Is the access key generated using a cryptographically secure random generator? The gate checks its format, but the generation process is outside the named context; do not share actual credentials.
- **iam-specialist**: Is global secret rotation sufficient for emergency revocation, and who owns that procedure?
- **iam-specialist**: Does the approved privacy boundary permit previously downloaded static assets to remain available offline? public/sw.js:35-40 serves cached assets without rechecking the hosting session.
- **privacy-specialist**: What request metadata is retained by the actual hosting configuration, for what purpose, for how long, and who can access or delete it?
- **privacy-specialist**: What verifies that the target D1 database and deployed assets contain only synthetic data? The preparation script validates identifier syntax, not contents or provenance.
- **privacy-specialist**: Will the DEMO remain owner-only? Inviting external testers would require reassessing notice, access withdrawal, support requests and metadata handling.
- **ai-safety-specialist**: Is continued access to downloaded static assets and the offline shell after revocation acceptable?
- **ai-safety-specialist**: What evidence will the owner require before approving deployment, including routing checks and iPhone installed-PWA tests?
- **ai-safety-specialist**: Who owns emergency secret rotation, and how will they verify recovery without logging credentials?
- **qa-lead**: What approved URL or access route will the iPhone use? The generated config disables workers.dev and preview URLs and declares no route; the intended delivery path needs acceptance evidence.
- **qa-lead**: After expiry or key rotation, may previously cached icons, static scripts and the offline shell remain available?
- **qa-lead**: What measurable mobile task must succeed to justify this perimeter's maintenance cost? The packet establishes a private testing need, but provides no evidence of willingness to pay or product differentiation.

## Verification

See `08-verification.json` in the audit directory. Approved work is not considered verified until the listed specialists re-check implementation evidence.
