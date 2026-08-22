# Rafael Council — Блок 0 — контрольная точка Пульс Логистика v1.7

## Исполнительное резюме

Контрольная точка Block 0 содержит 57 канонических RAF: 42 P1, 15 P2 и 0 P0. Детерминированные итоги: 45 APPROVED, 2 EXPERIMENT, 6 OWNER_DECISION, 3 NEEDS_RESEARCH, 1 BACKLOG; кворум достигнут по всем 57 находкам, валидных и невалидных вето нет. Вердикт разделён: DEMO — CONDITIONAL GO только в режиме синтетических данных и с явными ограничениями; корпоративный пилот с данными сотрудников — NO-GO до закрытия owner/research, data, IAM/security/privacy и operational gates. Сильная основа подтверждена прохождением lint, production build, artifact validation и 7/7 E2E; при этом unit/integration baseline остаётся 33/34 до утверждения контракта RAF-QA-001. Несогласие не скрыто: сохранены 84 отличающихся голоса по 18 находкам и 21 нормализационное напряжение; консенсус не считается доказательством. Ограничение процесса: 17 ролей прошли стадии последовательно в четырёх переиспользуемых native worker contexts; blind independent stage сохранила изоляцию выводов, но это не 17 статистически независимых runtime.

Совет зарегистрировал **57** канонических RAF-находок из **101** независимых заявок. P0/P1: **42**. Детерминированные решения: APPROVED — 45, BACKLOG — 1, EXPERIMENT — 2, NEEDS_RESEARCH — 3, OWNER_DECISION — 6.

Статус реализации: **PENDING_IMPLEMENTATION**. Блок 0 не изменял код или данные продукта; принятые задачи требуют отдельного Issue → ветка → draft PR → проверка.

## Контрольная точка, статус и оценки

- Run: `20260822T040146-puls-v17-block0`
- Продукт: Пульс Логистика v1.7
- Ветка источника: `council/project-handover-v1.7`
- Commit: `7480163f30cfc39f13921cf435d81731191ae5b2` ([GitHub](https://github.com/NeSmotriNaManay/puls-logistika-v0.1/tree/7480163f30cfc39f13921cf435d81731191ae5b2))
- Панель: 17 специалистов
- Артефакты аудита: `audits/20260822T040146-puls-v17-block0`
- Baseline evidence: `audits/20260822T040146-puls-v17-block0/baseline-evidence.md`

Числовые оценки ниже — только дословные фрагменты независимых заключений; они не заменяют доказательства, security/privacy/accessibility gates или итоговое голосование.

| Специалист | Авторская оценка/статус |
|---|---|
| `devils-advocate` | Отдельная числовая оценка не указана |
| `simplicity-advocate` | Оценка простоты и управляемости: 5/10. / Оценку ниже 9/10 определяют не объём возможностей сам по себе, а несколько локализуемых источников случайной сложности: три параллельных механизма эволюции БД, записи внутри GET/read-path, дублирование meal/QR-команд, клиентский монолит, неподтверждаемые TypeScript-приведения API и append-only CSS. |
| `software-architect` | Архитектурная оценка: 6.2/10. |
| `application-security` | Независимая security-оценка: текущая синтетическая DEMO-версия — 6/10, готовность к пилоту — 2/10 как отдельная оценка, а не дефект DEMO. / Ниже 9/10 держат пять P1: race одноразовой активации, отсутствие step-up и границы сессии при повышении прав, неотделённые DEMO-мутаторы, неатомарный audit trail и обходимый rate limit. |
| `iam-specialist` | Независимая IAM-оценка: 5.8/10. / Однако до оценки 9/10 не хватает шести обязательных исправлений: пять P1-гейтов и один P2-дефект. |
| `database-data-engineer` | Оценка слоя данных: 5.8/10. |
| `privacy-specialist` | Независимая privacy-оценка: DEMO — 5/10, готовность к пилоту с реальными данными — 1/10 как отдельная оценка. / Ниже 9/10 держат шесть P1. |
| `legal-compliance` | Отдельная числовая оценка не указана |
| `product-manager` | Product readiness: 6/10 для убедительной функциональной DEMO и 3/10 для корпоративного пилота. / Ни один из этих контуров не достигает правила 9/10. |
| `ui-design-system` | Независимая оценка UI/Design System: 6.4/10. / Набор иконок можно сохранить как 9/10. |
| `frontend-engineer` | Независимая frontend-оценка: 6,7/10. / До оценки 9/10 не позволяют подняться два P1 pilot-gate и четыре P2: клиент не закрывает сессию fail-closed при сетевой ошибке/удалённом отзыве, DEMO и будущий pilot не разделены техническим режимом, весь продукт собран в одном крупном client-component, интерфейс системно использует текст и touch-targets меньше собственных норм, модальные окна не управляют клавиатурным фокусом, а E2E остаётся smoke-набором. |
| `ux-accessibility` | Оценка UX Research / Accessibility для контрольной точки: 6.1/10. |
| `ux-architect` | UX/IA-оценка контрольной точки: 6.8/10. / Однако до уровня 9/10 и корпоративного пилота не допускают два P1: фиктивное завершение операторской сессии и опасное смешение ошибок загрузки с достоверными пустыми/успешными состояниями. |
| `qa-lead` | Независимая QA-оценка: 5.4/10. / Оценка ниже 9/10 основана на конкретных исполняемых и документальных разрывах, а не на количестве тестов. |
| `operations-release` | Отдельная числовая оценка не указана |
| `data-bi-analyst` | Оценка data/BI: 5/10 для демонстрации механики и 2/10 для корпоративного пилота. / Ни один проверенный аналитический контур не достигает порога 9/10; проблемы относятся к реализованной логике, а не только к отсутствующей production-инфраструктуре. |
| `qa-experience-performance` | Отдельная числовая оценка не указана |

## Решения по RAF

Полные голоса и причины находятся в `06-decisions.json`; таблица не подменяет этот структурированный реестр.

| RAF | Приоритет | Область | Решение | Баллы голосов | Вето | Priority score | Блок |
|---|---:|---|---|---|---|---:|---|
| `RAF-UI-002` | P1 | ui | **APPROVED** | {'APPROVED': 15.7} | — | 2.4750 | `block-2-ux-ui-design` |
| `RAF-UX-003` | P1 | ux | **OWNER_DECISION** | {'OWNER_DECISION': 15.72} | — | 2.4750 | `block-1-decisions-and-baseline` |
| `RAF-PRIV-001` | P1 | privacy | **APPROVED** | {'APPROVED': 15.29} | — | 2.2275 | `block-1-decisions-and-baseline` |
| `RAF-IAM-004` | P1 | authentication | **APPROVED** | {'APPROVED': 15.22} | — | 2.0000 | `block-4-pilot-trust-boundary` |
| `RAF-QA-001` | P1 | qa | **OWNER_DECISION** | {'OWNER_DECISION': 15.62} | — | 2.0000 | `block-1-decisions-and-baseline` |
| `RAF-IAM-002` | P1 | authentication | **APPROVED** | {'APPROVED': 14.97} | — | 1.9800 | `block-4-pilot-trust-boundary` |
| `RAF-DATA-002` | P1 | database | **APPROVED** | {'APPROVED': 15.25} | — | 1.6667 | `block-3-domain-data-integrity` |
| `RAF-PROD-003` | P1 | product | **APPROVED** | {'APPROVED': 15.98} | — | 1.6667 | `block-2-ux-ui-design` |
| `RAF-QA-002` | P1 | qa | **APPROVED** | {'APPROVED': 14.77} | — | 1.6667 | `block-7-quality-performance-assurance` |
| `RAF-BI-001` | P1 | analytics | **APPROVED** | {'APPROVED': 11.24, 'OWNER_DECISION': 3.62} | — | 1.6500 | `block-3-domain-data-integrity` |
| `RAF-DATA-005` | P1 | database | **APPROVED** | {'APPROVED': 15.38} | — | 1.6500 | `block-3-domain-data-integrity` |
| `RAF-IAM-003` | P1 | authentication | **APPROVED** | {'APPROVED': 14.81} | — | 1.6500 | `block-4-pilot-trust-boundary` |
| `RAF-PROD-001` | P1 | product | **OWNER_DECISION** | {'APPROVED': 4.62, 'OWNER_DECISION': 11.28} | — | 1.6500 | `block-1-decisions-and-baseline` |
| `RAF-UX-001` | P1 | ux | **APPROVED** | {'APPROVED': 15.99} | — | 1.6500 | `block-2-ux-ui-design` |
| `RAF-ARCH-003` | P1 | architecture | **APPROVED** | {'APPROVED': 14.71} | — | 1.4850 | `block-6-platform-release-operations` |
| `RAF-OPS-004` | P1 | operations | **APPROVED** | {'APPROVED': 15.06} | — | 1.4850 | `block-6-platform-release-operations` |
| `RAF-PRIV-003` | P1 | privacy | **APPROVED** | {'APPROVED': 15.26} | — | 1.4850 | `block-4-pilot-trust-boundary` |
| `RAF-IAM-006` | P1 | authorization | **APPROVED** | {'APPROVED': 14.86} | — | 1.4700 | `block-4-pilot-trust-boundary` |
| `RAF-LEG-001` | P1 | legal | **OWNER_DECISION** | {'APPROVED': 3.58, 'NEEDS_RESEARCH': 4.55, 'OWNER_DECISION': 7.41} | — | 1.4143 | `block-1-decisions-and-baseline` |
| `RAF-PRIV-004` | P1 | privacy | **NEEDS_RESEARCH** | {'APPROVED': 4.23, 'NEEDS_RESEARCH': 5.51, 'OWNER_DECISION': 5.42} | — | 1.4143 | `block-1-decisions-and-baseline` |
| `RAF-SIM-001` | P1 | engineering | **APPROVED** | {'APPROVED': 15.0} | — | 1.4143 | `block-3-domain-data-integrity` |
| `RAF-UI-001` | P1 | ui | **APPROVED** | {'APPROVED': 15.72} | — | 1.2857 | `block-2-ux-ui-design` |
| `RAF-AUDIT-001` | P1 | compliance | **APPROVED** | {'APPROVED': 15.28} | — | 1.2500 | `block-4-pilot-trust-boundary` |
| `RAF-OPS-002` | P1 | reliability | **APPROVED** | {'APPROVED': 15.1} | — | 1.2500 | `block-6-platform-release-operations` |
| `RAF-QA-004` | P1 | qa | **APPROVED** | {'APPROVED': 15.61} | — | 1.2500 | `block-7-quality-performance-assurance` |
| `RAF-QA-005` | P1 | qa | **APPROVED** | {'APPROVED': 15.45} | — | 1.2500 | `block-1-decisions-and-baseline` |
| `RAF-ARCH-001` | P1 | architecture | **APPROVED** | {'APPROVED': 15.29} | — | 1.2375 | `block-3-domain-data-integrity` |
| `RAF-DATA-004` | P1 | database | **APPROVED** | {'APPROVED': 11.37, 'OWNER_DECISION': 3.62} | — | 1.2375 | `block-3-domain-data-integrity` |
| `RAF-IAM-005` | P1 | authorization | **APPROVED** | {'APPROVED': 11.83, 'OWNER_DECISION': 3.36} | — | 1.2375 | `block-4-pilot-trust-boundary` |
| `RAF-OPS-001` | P1 | operations | **APPROVED** | {'APPROVED': 8.41, 'OWNER_DECISION': 7.44} | — | 1.2375 | `block-5-warehouse-service-workflow` |
| `RAF-OPS-003` | P1 | operations | **APPROVED** | {'APPROVED': 14.33, 'EXPERIMENT': 0.9} | — | 1.2375 | `block-6-platform-release-operations` |
| `RAF-PRIV-005` | P1 | privacy | **NEEDS_RESEARCH** | {'NEEDS_RESEARCH': 10.75, 'OWNER_DECISION': 4.02} | — | 1.2375 | `block-1-decisions-and-baseline` |
| `RAF-PROD-004` | P1 | product | **OWNER_DECISION** | {'OWNER_DECISION': 15.78} | — | 1.2375 | `block-1-decisions-and-baseline` |
| `RAF-QA-003` | P1 | qa | **APPROVED** | {'APPROVED': 15.08} | — | 1.2375 | `block-7-quality-performance-assurance` |
| `RAF-QA-007` | P1 | qa | **APPROVED** | {'APPROVED': 15.6} | — | 1.2375 | `block-2-ux-ui-design` |
| `RAF-REL-001` | P1 | reliability | **APPROVED** | {'APPROVED': 15.29} | — | 1.2375 | `block-6-platform-release-operations` |
| `RAF-DATA-001` | P1 | database | **APPROVED** | {'APPROVED': 15.05} | — | 1.1111 | `block-3-domain-data-integrity` |
| `RAF-PRIV-002` | P1 | privacy | **NEEDS_RESEARCH** | {'APPROVED': 3.89, 'NEEDS_RESEARCH': 10.71} | — | 1.1000 | `block-1-decisions-and-baseline` |
| `RAF-PROD-005` | P1 | product | **APPROVED** | {'APPROVED': 15.22} | — | 1.1000 | `block-1-decisions-and-baseline` |
| `RAF-PERF-001` | P1 | performance | **EXPERIMENT** | {'EXPERIMENT': 15.03} | — | 1.0913 | `block-7-quality-performance-assurance` |
| `RAF-ARCH-002` | P1 | architecture | **APPROVED** | {'APPROVED': 15.76} | — | 1.0000 | `block-4-pilot-trust-boundary` |
| `RAF-IAM-001` | P1 | iam | **APPROVED** | {'APPROVED': 13.25, 'NEEDS_RESEARCH': 1.89} | — | 0.9900 | `block-4-pilot-trust-boundary` |
| `RAF-PROD-002` | P2 | product | **APPROVED** | {'APPROVED': 14.12, 'OWNER_DECISION': 0.97} | — | 2.2275 | `block-1-decisions-and-baseline` |
| `RAF-BI-003` | P2 | analytics | **APPROVED** | {'APPROVED': 10.37, 'OWNER_DECISION': 4.24} | — | 1.9800 | `block-3-domain-data-integrity` |
| `RAF-A11Y-003` | P2 | accessibility | **APPROVED** | {'APPROVED': 14.08, 'EXPERIMENT': 0.96} | — | 1.9600 | `block-2-ux-ui-design` |
| `RAF-A11Y-002` | P2 | accessibility | **APPROVED** | {'APPROVED': 14.89} | — | 1.7325 | `block-2-ux-ui-design` |
| `RAF-SEC-001` | P2 | security | **APPROVED** | {'APPROVED': 9.43, 'BACKLOG': 0.77, 'EXPERIMENT': 3.83} | — | 1.3860 | `block-4-pilot-trust-boundary` |
| `RAF-QA-006` | P2 | qa | **OWNER_DECISION** | {'OWNER_DECISION': 15.54} | — | 1.3333 | `block-1-decisions-and-baseline` |
| `RAF-A11Y-001` | P2 | accessibility | **APPROVED** | {'APPROVED': 15.04} | — | 1.3200 | `block-2-ux-ui-design` |
| `RAF-BI-004` | P2 | analytics | **APPROVED** | {'APPROVED': 14.52} | — | 1.3200 | `block-3-domain-data-integrity` |
| `RAF-SIM-002` | P2 | engineering | **APPROVED** | {'APPROVED': 10.99, 'BACKLOG': 3.24} | — | 1.3067 | `block-8-code-simplicity-backlog` |
| `RAF-UX-002` | P2 | ux | **EXPERIMENT** | {'EXPERIMENT': 15.16} | — | 1.2933 | `block-2-ux-ui-design` |
| `RAF-OPS-005` | P2 | reliability | **APPROVED** | {'APPROVED': 14.56} | — | 1.1314 | `block-1-decisions-and-baseline` |
| `RAF-DATA-003` | P2 | database | **APPROVED** | {'APPROVED': 14.35} | — | 1.1200 | `block-3-domain-data-integrity` |
| `RAF-FE-001` | P2 | frontend | **BACKLOG** | {'APPROVED': 4.41, 'BACKLOG': 10.24} | — | 0.9900 | `block-8-code-simplicity-backlog` |
| `RAF-BI-002` | P2 | analytics | **APPROVED** | {'APPROVED': 14.4} | — | 0.9700 | `block-3-domain-data-integrity` |
| `RAF-UI-003` | P2 | ui | **APPROVED** | {'APPROVED': 11.45, 'BACKLOG': 3.45} | — | 0.8662 | `block-2-ux-ui-design` |

## Несогласия и вето

### RAF-A11Y-003 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `qa-experience-performance` → **EXPERIMENT** (0.96): HID throughput и AT announcement могут конфликтовать; bounded scanner+screen-reader test должен выбрать focus/retention behavior.

### RAF-BI-001 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `qa-lead` → **OWNER_DECISION** (0.90): Зерно заказа, service day и правила revoked/cancelled являются бизнес-контрактом; QA кодирует их после решения владельца.
  - `operations-release` → **OWNER_DECISION** (0.89): Service-day grain и inclusion rules определяют физический заказ; Operations не может вывести их из кода.
  - `data-bi-analyst` → **OWNER_DECISION** (0.98): Владелец должен утвердить entitlement grain, service day и inclusion/exclusion rules; затем fixtures доказывают формулу.
  - `qa-experience-performance` → **OWNER_DECISION** (0.85): Нагрузочные и correctness fixtures бессмысленны без owner-defined grain, service day и exclusion rules.

### RAF-BI-003 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `product-manager` → **OWNER_DECISION** (0.90): Distinct-person counting is clear, but the owner must approve KPI grain and the definition of a critical error.
  - `ui-design-system` → **OWNER_DECISION** (0.81): The presentation can be designed only after the accountable owner defines KPI grain, nulls and critical classification.
  - `frontend-engineer` → **OWNER_DECISION** (0.86): Counting distinct employees is implementable, but KPI grains and critical classifications need an approved domain definition.
  - `ux-accessibility` → **OWNER_DECISION** (0.78): Accessible KPI presentation still requires the owner to define grain, null semantics and critical classification.
  - `ux-architect` → **OWNER_DECISION** (0.89): Dashboard hierarchy depends on owner-approved metric grain, null behavior and critical classification.

### RAF-DATA-004 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `qa-lead` → **OWNER_DECISION** (0.89): Effective-date, late correction и closed-period policy должен определить владелец до выбора snapshot/as-of модели.
  - `operations-release` → **OWNER_DECISION** (0.90): Closed-period и late-correction policy должна быть утверждена владельцем до event-time implementation.
  - `data-bi-analyst` → **OWNER_DECISION** (0.97): Valid-time/system-time, late corrections и closed-period rule требуют authority decision до temporal model.
  - `qa-experience-performance` → **OWNER_DECISION** (0.86): Temporal correction rules и closed-period semantics должны быть решены до representative data fixtures.

### RAF-FE-001 — BACKLOG

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `software-architect` → **APPROVED** (0.84): Boundary/failure-mode review (frontend/frontend-client-boundaries-performance-budget): The author accepted incremental feature extraction with characterization tests and removed an unmeasured performance/lazy-loading requirement. Evidence pointer: [frontend-engineer#3] docs/ROADMAP.md:27-36 оставляет performance budget и bundle analysis невыполненными, поэтому влияние.
  - `application-security` → **APPROVED** (0.84): Threat-model review (frontend/frontend-client-boundaries-performance-budget): The author accepted incremental feature extraction with characterization tests and removed an unmeasured performance/lazy-loading requirement. Evidence pointer: [frontend-engineer#3] docs/ROADMAP.md:27-36 оставляет performance budget и bundle analysis невыполненными, поэтому влияние.
  - `database-data-engineer` → **APPROVED** (0.84): Data-integrity review (frontend/frontend-client-boundaries-performance-budget): The author accepted incremental feature extraction with characterization tests and removed an unmeasured performance/lazy-loading requirement. Evidence pointer: [frontend-engineer#3] docs/ROADMAP.md:27-36 оставляет performance budget и bundle analysis невыполненными, поэтому влияние.
  - `ui-design-system` → **APPROVED** (0.90): Incremental feature seams make shared UI primitives safer to introduce without a redesign rewrite.
  - `frontend-engineer` → **APPROVED** (0.99): The revised change-driven extraction removes the unsupported performance claim and avoids a broad rewrite.

### RAF-IAM-001 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `devils-advocate` → **NEEDS_RESEARCH** (0.95): Adversarial readiness review (iam/iam-corporate-identity-lifecycle): The pilot gate is real, but IdP, HR authority, stable identifiers and deprovisioning SLA are still unknown; a generic implementation would guess the contract. Evidence pointer: [iam-specialist#1] docs/ROADMAP.md:39-45 оставляет SSO, provisioning/deprovisioning, MFA и kiosk/individual operator.
  - `simplicity-advocate` → **NEEDS_RESEARCH** (0.94): Simplicity/value review (iam/iam-corporate-identity-lifecycle): The pilot gate is real, but IdP, HR authority, stable identifiers and deprovisioning SLA are still unknown; a generic implementation would guess the contract. Evidence pointer: [iam-specialist#1] docs/ROADMAP.md:39-45 оставляет SSO, provisioning/deprovisioning, MFA и kiosk/individual operator.

### RAF-IAM-005 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `product-manager` → **OWNER_DECISION** (0.90): Fresh step-up is mandatory, while auth age, dual approval and break-glass require an explicit operating-policy choice.
  - `ui-design-system` → **OWNER_DECISION** (0.79): Step-up states are necessary, but auth age, dual approval and break-glass need an approved interaction policy.
  - `ux-accessibility` → **OWNER_DECISION** (0.82): Step-up is justified, while auth age, dual approval and break-glass must balance security with accessible recovery.
  - `ux-architect` → **OWNER_DECISION** (0.85): Step-up is needed, but action-specific auth age, dual approval and emergency recovery are service-policy choices.

### RAF-LEG-001 — OWNER_DECISION

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `devils-advocate` → **NEEDS_RESEARCH** (0.95): Adversarial readiness review (legal/legal-employment-timekeeping-status): The misleading label is evidenced, but official/payroll status, governing policy and dispute source remain unresolved; only interim non-official labelling is safe. Evidence pointer: [legal-compliance#2] app/page.tsx:288-301.
  - `simplicity-advocate` → **NEEDS_RESEARCH** (0.94): Simplicity/value review (legal/legal-employment-timekeeping-status): The misleading label is evidenced, but official/payroll status, governing policy and dispute source remain unresolved; only interim non-official labelling is safe. Evidence pointer: [legal-compliance#2] app/page.tsx:288-301.
  - `application-security` → **NEEDS_RESEARCH** (0.87): Threat-model review (legal/legal-employment-timekeeping-status): The risk is credible, but a required factual or policy input is missing; implementation should not guess it. Evidence pointer: [legal-compliance#2] app/page.tsx:288-301.
  - `iam-specialist` → **NEEDS_RESEARCH** (0.87): Identity/privilege review (legal/legal-employment-timekeeping-status): The risk is credible, but a required factual or policy input is missing; implementation should not guess it. Evidence pointer: [legal-compliance#2] app/page.tsx:288-301.
  - `privacy-specialist` → **NEEDS_RESEARCH** (0.92): Purpose/minimization review (legal/legal-employment-timekeeping-status): The risk is credible, but a required factual or policy input is missing; implementation should not guess it. Evidence pointer: [legal-compliance#2] app/page.tsx:288-301.
  - `legal-compliance` → **APPROVED** (0.94): Legal/compliance review (legal/legal-employment-timekeeping-status): The repository evidence supports the finding, debate leaves no unresolved contradiction, and the acceptance contract is testable. Evidence pointer: [legal-compliance#2] app/page.tsx:288-301.
  - `ui-design-system` → **APPROVED** (0.90): Truthful «оперативный график» labels and export watermarks can proceed while legal ownership is finalized.
  - `frontend-engineer` → **APPROVED** (0.86): Renaming and watermarking can be implemented now while the official-source decision remains an explicit gate.
  - `ux-accessibility` → **APPROVED** (0.88): Plain truthful operational labels and watermarks reduce comprehension and dispute risk immediately.

### RAF-OPS-001 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `devils-advocate` → **OWNER_DECISION** (0.97): Adversarial readiness review (operations/operations-point-of-service-continuity): Lost-response/idempotent recovery is mandatory, but manual fallback and individual-versus-kiosk operation change an accepted decision and require an owner. Evidence pointer: [product-manager#2] docs/CONTRADICTIONS.md:13.
  - `simplicity-advocate` → **OWNER_DECISION** (0.96): Simplicity/value review (operations/operations-point-of-service-continuity): Lost-response/idempotent recovery is mandatory, but manual fallback and individual-versus-kiosk operation change an accepted decision and require an owner. Evidence pointer: [product-manager#2] docs/CONTRADICTIONS.md:13.
  - `software-architect` → **OWNER_DECISION** (0.96): Boundary/failure-mode review (operations/operations-point-of-service-continuity): Online idempotent recovery is required, but manual fallback and individual-versus-kiosk operation affect DEC and the operating model and require owner selection. Evidence pointer: [product-manager#2] docs/CONTRADICTIONS.md:13.
  - `application-security` → **OWNER_DECISION** (0.91): Threat-model review (operations/operations-point-of-service-continuity): Online idempotent recovery is required, but manual fallback and individual-versus-kiosk operation affect DEC and the operating model and require owner selection. Evidence pointer: [product-manager#2] docs/CONTRADICTIONS.md:13.
  - `iam-specialist` → **OWNER_DECISION** (0.91): Identity/privilege review (operations/operations-point-of-service-continuity): Online idempotent recovery is required, but manual fallback and individual-versus-kiosk operation affect DEC and the operating model and require owner selection. Evidence pointer: [product-manager#2] docs/CONTRADICTIONS.md:13.
  - `database-data-engineer` → **OWNER_DECISION** (0.91): Data-integrity review (operations/operations-point-of-service-continuity): Online idempotent recovery is required, but manual fallback and individual-versus-kiosk operation affect DEC and the operating model and require owner selection. Evidence pointer: [product-manager#2] docs/CONTRADICTIONS.md:13.
  - `privacy-specialist` → **OWNER_DECISION** (0.91): Purpose/minimization review (operations/operations-point-of-service-continuity): Online idempotent recovery is required, but manual fallback and individual-versus-kiosk operation affect DEC and the operating model and require owner selection. Evidence pointer: [product-manager#2] docs/CONTRADICTIONS.md:13.
  - `legal-compliance` → **OWNER_DECISION** (0.91): Legal/compliance review (operations/operations-point-of-service-continuity): Online idempotent recovery is required, but manual fallback and individual-versus-kiosk operation affect DEC and the operating model and require owner selection. Evidence pointer: [product-manager#2] docs/CONTRADICTIONS.md:13.

### RAF-OPS-003 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `devils-advocate` → **EXPERIMENT** (0.90): Adversarial readiness review (operations/operations-observability-slo-alerting): The gap is credible, but the correct SLO/alert targets need a small four-journey telemetry baseline before broader rollout. Evidence pointer: [operations-release#5] docs/ROADMAP.md:51-64.

### RAF-PRIV-002 — NEEDS_RESEARCH

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `product-manager` → **APPROVED** (0.92): The pilot cannot define legitimate product use without a complete purpose and processing map.
  - `ui-design-system` → **APPROVED** (0.72): A field cannot be responsibly designed without a stated purpose, recipient and lifecycle.
  - `frontend-engineer` → **APPROVED** (0.80): A field-purpose map is necessary to implement DTO, retention and access boundaries coherently.
  - `ux-accessibility` → **APPROVED** (0.69): Field purpose and monitoring assessment are prerequisites to a defensible accessible form.
  - `ux-architect` → **APPROVED** (0.76): Purpose and monitoring boundaries are necessary to decide which information belongs in each journey.

### RAF-PRIV-004 — NEEDS_RESEARCH

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `application-security` → **OWNER_DECISION** (0.91): Threat-model review (privacy/privacy-identifiable-monitoring-export-controls): Aggregate-by-default is a safe interim control, but any identifiable monitoring export needs an approved purpose, recipient and applicable legal/privacy basis. Evidence pointer: [privacy-specialist#4] lib/demo-reports.ts:299-375 выбирает и экспортирует по каждому meal event табельный код, ФИО, команду.
  - `iam-specialist` → **OWNER_DECISION** (0.96): Identity/privilege review (privacy/privacy-identifiable-monitoring-export-controls): Aggregate-by-default is a safe interim control, but any identifiable monitoring export needs an approved purpose, recipient and applicable legal/privacy basis. Evidence pointer: [privacy-specialist#4] lib/demo-reports.ts:299-375 выбирает и экспортирует по каждому meal event табельный код, ФИО, команду.
  - `product-manager` → **APPROVED** (0.93): Identifiable monitoring exports need a separate purpose, permission and distribution trail.
  - `ui-design-system` → **APPROVED** (0.81): Identifiable exports require visibly distinct permission, purpose and file classification states.
  - `frontend-engineer` → **APPROVED** (0.87): Dedicated export permissions and purpose metadata are concrete server and file-boundary controls.
  - `ux-accessibility` → **APPROVED** (0.78): Separate identifiable-export permissions need explicit understandable purpose and consequence states.
  - `ux-architect` → **APPROVED** (0.84): Identifiable export must be a distinct, purpose-aware journey rather than a routine report action.
  - `qa-lead` → **OWNER_DECISION** (0.88): Допустимые named-export purposes и recipients являются owner/legal policy; агрегат остаётся default до решения.
  - `operations-release` → **OWNER_DECISION** (0.88): Named meal/time export требует утверждённых purpose, recipient и scope; до решения Operations поддерживает только aggregates.
  - `data-bi-analyst` → **OWNER_DECISION** (0.97): Именные meal/time reports требуют owner-approved purpose и recipient; BI сохраняет aggregates как default.
  - `qa-experience-performance` → **OWNER_DECISION** (0.82): Named export use cases и recipients должны быть утверждены; performance tests используют aggregates/synthetic scope до решения.

### RAF-PRIV-005 — NEEDS_RESEARCH

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `product-manager` → **OWNER_DECISION** (0.92): A purge workflow is mandatory, while retention periods and legal-hold rules require the accountable legal owner.
  - `ui-design-system` → **OWNER_DECISION** (0.75): Deletion UX is necessary, but retention and legal-hold policies must be supplied by accountable owners.
  - `frontend-engineer` → **OWNER_DECISION** (0.82): Purge jobs are implementable only after accountable owners set retention, hold and rights rules.
  - `ux-accessibility` → **OWNER_DECISION** (0.73): Rights workflows need accessible implementation, but retention and hold rules require accountable policy owners.
  - `ux-architect` → **OWNER_DECISION** (0.80): Deletion and rights flows depend on accountable retention and legal-hold policy choices.

### RAF-PROD-001 — OWNER_DECISION

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `product-manager` → **APPROVED** (0.98): The revised manual-handoff default makes DEMO truthful and avoids inventing a supplier integration.
  - `ui-design-system` → **APPROVED** (0.91): Renaming the card to recommendation and exposing manual handoff removes a concrete misleading status.
  - `frontend-engineer` → **APPROVED** (0.91): The revised manual handoff fixes misleading copy now and defers digital order states until a real supplier contract exists.
  - `ux-accessibility` → **APPROVED** (0.86): «Recommendation» plus explicit handoff is more understandable than an unsupported order status.
  - `ux-architect` → **APPROVED** (0.96): A recommendation with explicit manual handoff accurately ends the current journey without inventing supplier states.

### RAF-PROD-002 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `devils-advocate` → **OWNER_DECISION** (0.97): Adversarial readiness review (product/product-pilot-outcomes-governance): A pilot cannot claim success without an accountable owner and thresholds; those values must be signed by the owner, not invented by reviewers. Evidence pointer: [product-manager#4] docs/ROADMAP.md:41.

### RAF-SEC-001 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `database-data-engineer` → **BACKLOG** (0.77): Data-integrity review (security/web-security-csp-browser-containment): The finding is credible, but this role sequences the P2 remediation behind unresolved P1 pilot gates; this is deferral, not rejection. Evidence pointer: [application-security#6] next.config.ts:1-7 не добавляет environment-specific headers или nonce на уровне приложения.
  - `product-manager` → **EXPERIMENT** (0.82): A bounded report-only CSP inventory should validate required origins before safe enforcement.
  - `ui-design-system` → **EXPERIMENT** (0.71): Report-only CSP is the bounded way to discover legitimate UI resources before enforcement.
  - `frontend-engineer` → **EXPERIMENT** (0.90): A report-only origin inventory is the correct bounded precursor to nonce/hash-based enforcement.
  - `ux-accessibility` → **EXPERIMENT** (0.68): Report-only CSP should first verify that enforcement does not break assistive or application resources.
  - `ux-architect` → **EXPERIMENT** (0.72): Report-only CSP is a bounded discovery step before enforcement changes the user journey.

### RAF-SIM-002 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `devils-advocate` → **BACKLOG** (0.88): Adversarial readiness review (engineering/simplicity-runtime-api-contracts): The accepted remedy is one narrow runtime-contract module for critical auth/schedule/meal boundaries, not platform-wide schemas or codegen. Evidence pointer: [simplicity-advocate#5] docs/ROADMAP.md:33 прямо оставляет API contract schemas невыполненным quality gate.
  - `privacy-specialist` → **BACKLOG** (0.78): Purpose/minimization review (engineering/simplicity-runtime-api-contracts): The author accepted a narrow shared runtime-contract module only for critical auth/schedule/meal boundaries, avoiding platform-wide codegen. Evidence pointer: [simplicity-advocate#5] docs/ROADMAP.md:33 прямо оставляет API contract schemas невыполненным quality gate.
  - `legal-compliance` → **BACKLOG** (0.78): Legal/compliance review (engineering/simplicity-runtime-api-contracts): The author accepted a narrow shared runtime-contract module only for critical auth/schedule/meal boundaries, avoiding platform-wide codegen. Evidence pointer: [simplicity-advocate#5] docs/ROADMAP.md:33 прямо оставляет API contract schemas невыполненным quality gate.
  - `data-bi-analyst` → **BACKLOG** (0.80): P2 contract layer валиден, но текущий scope auth/schedule/meal; переносить при изменении endpoint, не как отдельную платформу.

### RAF-UI-003 — APPROVED

- Действительные вето: нет
- Недействительные вето: нет
- Несогласные голоса:
  - `devils-advocate` → **BACKLOG** (0.88): Adversarial readiness review (ui/ui-design-system-css-token-governance): The accepted remedy preserves the current visual identity and mechanically removes undefined tokens/duplicates after the required Council Decision. Evidence pointer: [ui-design-system#5] app/globals.css:1260 использует var(--text-muted), которого нет среди токенов app/globals.css:3-38.
  - `legal-compliance` → **BACKLOG** (0.78): Legal/compliance review (ui/ui-design-system-css-token-governance): The author accepted consolidation within the existing visual system after the required Council Decision, without a redesign or new component platform. Evidence pointer: [ui-design-system#5] app/globals.css:1260 использует var(--text-muted), которого нет среди токенов app/globals.css:3-38.
  - `operations-release` → **BACKLOG** (0.89): Token cleanup доказан, но не pilot blocker; выполнять после Council Decision по мере затронутых UI changes.
  - `data-bi-analyst` → **BACKLOG** (0.90): Token consolidation не влияет непосредственно на metric truth; выполнять после Council Decision малыми visual-regression PR.

## Порядок блоков

1. **Решения владельца, исследования и правдивый baseline** (`block-1-decisions-and-baseline`) — `RAF-LEG-001`, `RAF-PRIV-001`, `RAF-PRIV-002`, `RAF-PRIV-004`, `RAF-PRIV-005`, `RAF-PROD-001`, `RAF-PROD-002`, `RAF-PROD-004`, `RAF-PROD-005`, `RAF-QA-001`, `RAF-QA-005`, `RAF-QA-006`, `RAF-UX-003`, `RAF-OPS-005`
   - Цель: Закрыть обязательные продуктовые и юридические решения, убрать ложноположительный baseline и отделить демонстрационные допущения от готовности пилота.
   - Охват: Owner decisions, privacy research, pilot boundaries, acceptance contracts, deterministic tests, approved demo/pilot truth contract and restore controls.
   - Обязательные перспективы: `product`, `legal`, `privacy`, `qa`, `operations`, `ux`
   - Зависимости: Контрольная точка v1.7 (блок 0) принята как исходный реестр
   - Критерии входа: Реестр 57 RAF и детерминированные решения блока 0 опубликованы в GitHub; Код продукта остаётся на зафиксированном commit 7480163f30cfc39f13921cf435d81731191ae5b2; Для каждого owner/research вопроса назначены ответственный и срок
   - Внутренние шлюзы: фаза 1 «Решения и исследования до реализации» [RAF-LEG-001, RAF-PRIV-002, RAF-PRIV-004, RAF-PRIV-005, RAF-PROD-001, RAF-PROD-004, RAF-QA-001, RAF-QA-006, RAF-UX-003] — Ни одна implementation-ветка блока 1 не начинается, пока решения и research artifacts не приняты и не записаны.; фаза 2 «Реализация правдивого baseline» [RAF-PRIV-001, RAF-PROD-002, RAF-PROD-005, RAF-QA-005, RAF-OPS-005] — Реализация следует только утверждённым контрактам фазы 1; UI-тексты и визуальная маркировка остаются в Block 2.
   - Выходные доказательства: Шесть решений владельца записаны с обоснованием, владельцем и датой пересмотра; Три privacy research-gate закрыты проверяемыми артефактами; Baseline тестов детерминированно зелёный; интеграционные сценарии изолированы; Утверждены demo/pilot truth contract, матрица происхождения данных и точная терминология; их применение ко всем UI-текстам явно передано в Block 2; Определены acceptance matrix, browser/device matrix и безопасное восстановление demo-состояния
   - GitHub-процесс: Issue на каждый согласованный пакет RAF → ветка codex/block-1-* → draft PR → проверки и доказательства → повторный совет → merge только после принятия.
2. **UX, UI и дизайн** (`block-2-ux-ui-design`) — `RAF-A11Y-001`, `RAF-A11Y-002`, `RAF-A11Y-003`, `RAF-PROD-003`, `RAF-QA-007`, `RAF-UI-001`, `RAF-UI-002`, `RAF-UI-003`, `RAF-UX-001`, `RAF-UX-002`
   - Цель: Довести пользовательский опыт и визуальное исполнение до согласованного уровня качества без ограничения текущей компоновкой, сохранив только те решения, которые выдерживают оценку совета.
   - Охват: Каждый экран, кнопка, форма, иконка, текст, шрифт, состояние, mobile и accessibility
   - Обязательные перспективы: `ux`, `ui`, `brand`, `accessibility`, `frontend`
   - Зависимости: Приняты продуктовые решения, operator-session semantics и acceptance contracts блока 1
   - Критерии входа: Truth contract и терминология блока 1 утверждены; Составлен полный inventory экранов, компонентов, ролей, состояний и viewport; Зафиксированы исходные desktop/mobile screenshots и accessibility baseline
   - Внутренние шлюзы: фаза 1 «Исследование IA и дизайн-направления» [RAF-UX-002, RAF-QA-007] — Mobile IA experiment, content hierarchy и экранно-состоянийная матрица приняты до масштабного редизайна.; фаза 2 «Система и реализация» [RAF-A11Y-001, RAF-A11Y-002, RAF-A11Y-003, RAF-PROD-003, RAF-UI-001, RAF-UI-002, RAF-UI-003, RAF-UX-001] — Изменения вносятся небольшими PR по согласованной системе, с visual regression и accessibility evidence.; фаза 3 «Повторная оценка» [verification only] — Совет повторно оценивает каждый экран и ключевое состояние; блок закрывается только при оценке ≥9/10 и визуальных доказательствах.
   - Выходные доказательства: Повторная оценка ≥9 и визуальные доказательства; Скриншоты всех экранов и ключевых состояний на desktop и mobile до/после; Проверены default, hover, focus, active, disabled, loading, empty, error, success и permission-denied состояния; Пройдены keyboard-only, screen reader semantics, contrast, zoom/reflow и reduced-motion проверки; Нет незакрытых P0/P1 по UX, UI, brand, accessibility или frontend
   - GitHub-процесс: Согласованный design brief и матрица экранов → ветка codex/block-2-* → небольшие reviewable PR → visual regression и accessibility evidence → повторный совет с оценкой по каждому экрану → merge при оценке ≥9/10.
3. **Доменная логика, данные и отчётность** (`block-3-domain-data-integrity`) — `RAF-ARCH-001`, `RAF-BI-001`, `RAF-BI-002`, `RAF-BI-003`, `RAF-BI-004`, `RAF-DATA-001`, `RAF-DATA-002`, `RAF-DATA-003`, `RAF-DATA-004`, `RAF-DATA-005`, `RAF-SIM-001`
   - Цель: Сделать переходы состояний, расчёты и отчёты атомарными, воспроизводимыми и основанными на одном источнике истины.
   - Охват: Domain state machine, transactional mutations, time and aggregation semantics, exports and reporting truth.
   - Обязательные перспективы: `architecture`, `database`, `analytics`, `product`, `qa`
   - Зависимости: Приняты правила рабочего времени, смен, питания и authoritative workforce source из блока 1
   - Критерии входа: Domain glossary, owner decisions и temporal rules утверждены; Контрольные data fixtures и ожидаемые расчёты зафиксированы; Есть backup текущей схемы и проверяемый rollback plan
   - Внутренние шлюзы: фаза 0 «Единый migration ledger» [RAF-DATA-001] — Canonical migration ledger и проверки empty→latest/N-1→latest зелёные до любого schema-changing PR блока 3.
   - Выходные доказательства: State-transition contract и инварианты покрыты unit/integration/property tests; Конкурентные и повторные запросы не создают дубли, частичные записи или расхождения; UI, API, export и analytics дают одинаковые результаты на контрольных наборах; Timezone, границы дня/смены и исторические изменения проверены отдельными сценариями
   - GitHub-процесс: Контракт и миграционный план в Issue → отдельные schema/domain/API PR → обратная совместимость и data fixtures → совет и merge после проверки инвариантов.
4. **Контур доверия пилота: IAM, безопасность и приватность** (`block-4-pilot-trust-boundary`) — `RAF-ARCH-002`, `RAF-AUDIT-001`, `RAF-IAM-001`, `RAF-IAM-002`, `RAF-IAM-003`, `RAF-IAM-004`, `RAF-IAM-005`, `RAF-IAM-006`, `RAF-PRIV-003`, `RAF-SEC-001`
   - Цель: Заменить демонстрационные механизмы доверия на пригодный для пилота контур идентификации, авторизации, аудита и защиты персональных данных.
   - Охват: Authentication, authorization, session lifecycle, identity provisioning, auditability, privacy controls and security boundary.
   - Обязательные перспективы: `security`, `iam`, `privacy`, `architecture`, `operations`, `qa`
   - Зависимости: В блоке 1 согласованы legal/privacy basis, retention и authoritative identity source; Доменная модель и транзакционные границы блока 3 стабильны
   - Критерии входа: Утверждены IdP/HR authority, stable identifiers, deprovisioning SLA и kiosk/individual operating model; Privacy inventory, purposes, recipients, retention и legal-hold rules приняты; Threat model и перечень privileged actions согласованы
   - Выходные доказательства: Ни один privileged action не доверяет role, user или warehouse из клиента; Session, MFA/SSO decision, provisioning/deprovisioning и emergency access проверены; Audit trail защищён от незаметного изменения и связывает действие с подтверждённой личностью; Threat model, abuse tests, dependency scan и privacy controls не имеют незакрытых P0/P1; Реальные данные сотрудников запрещены до принятия этого шлюза
   - GitHub-процесс: Threat model и ADR → изолированные security PR → security tests и red-team evidence → повторный совет → pilot-data gate только после merge.
5. **Складской сервис и операционный процесс** (`block-5-warehouse-service-workflow`) — `RAF-OPS-001`
   - Цель: Проверить и довести сквозной рабочий процесс склада, включая исключения, поддержку, ответственность и восстановление обслуживания.
   - Охват: Operational service blueprint, warehouse exceptions, support ownership, escalation and continuity of critical workflows.
   - Обязательные перспективы: `operations`, `product`, `ux`, `qa`, `support`
   - Зависимости: Product decisions блока 1 и pilot trust boundary блока 4 приняты
   - Критерии входа: Определены реальные роли, площадка и representative operating scenarios; Назначены владельцы сервиса, поддержки и эскалации; Staging безопасно отделён от production data
   - Выходные доказательства: Service blueprint подтверждён представителями реальных ролей склада; Happy path, late/missing employee, connectivity loss, correction, cancellation и escalation отработаны; Назначены SLA/SLO, support owner и runbooks для критических сбоев
   - GitHub-процесс: Service-blueprint Issue → workflow PR и runbooks → сценарная приёмка на staging → совет → merge.
6. **Платформа, релиз и эксплуатация** (`block-6-platform-release-operations`) — `RAF-ARCH-003`, `RAF-OPS-002`, `RAF-OPS-003`, `RAF-OPS-004`, `RAF-REL-001`
   - Цель: Подготовить воспроизводимую, наблюдаемую и обратимо разворачиваемую среду для пилота.
   - Охват: Configuration, migrations, observability, backups, deployment, rollback, resilience and operational ownership.
   - Обязательные перспективы: `architecture`, `database`, `operations`, `reliability`, `security`, `qa`
   - Зависимости: Стабильные domain/data и trust boundaries блоков 3–4
   - Критерии входа: Canonical migration ledger блока 3 принят; Определены environments, release owner, SLO и recovery targets; Доступна изолированная staging-среда без реальных данных сотрудников
   - Выходные доказательства: Environment configuration и secrets не смешаны с кодом или demo defaults; Миграции, backup/restore, rollback и disaster scenario доказаны на staging; Определены SLI/SLO, dashboards, alerts и on-call ownership; Повторный deploy из чистой среды воспроизводим и документирован
   - GitHub-процесс: ADR/runbook Issue → infra/config PR → staging deployment evidence → rollback drill → совет → merge/release candidate.
7. **Качество, производительность и сквозная проверка** (`block-7-quality-performance-assurance`) — `RAF-PERF-001`, `RAF-QA-002`, `RAF-QA-003`, `RAF-QA-004`
   - Цель: Подтвердить критические сценарии, объёмы и нефункциональные свойства до допуска пилота.
   - Охват: Test architecture, E2E coverage, data-volume performance experiment, regression, failure injection and acceptance traceability.
   - Обязательные перспективы: `qa`, `performance`, `reliability`, `operations`, `product`
   - Зависимости: Функциональные блоки 2–6 собраны на staging
   - Критерии входа: Release candidate и immutable commit SHA зафиксированы; Согласованы объём, concurrency, browser/device matrix и performance budgets; Все acceptance criteria предыдущих блоков трассируются к тестам или явным GAP
   - Выходные доказательства: Критические роли и workflows покрыты независимыми E2E сценариями; Performance experiment проведён на согласованном объёме и имеет измеряемый verdict; Regression, concurrency, network/error и recovery сценарии зелёные; Каждый принятый RAF имеет ссылку на проверяемое acceptance evidence
   - GitHub-процесс: Test-plan Issue → test/performance PR → CI artifacts и benchmark report → совет → merge только при доказанном exit criteria.
8. **Простота кода и управляемый технический долг** (`block-8-code-simplicity-backlog`) — `RAF-FE-001`, `RAF-SIM-002`
   - Цель: Снизить стоимость сопровождения точечными рефакторингами после стабилизации поведения, не переписывая продукт заново.
   - Охват: Targeted frontend decomposition, duplication removal and maintainability improvements with invariant behavior.
   - Обязательные перспективы: `frontend`, `architecture`, `simplicity`, `qa`
   - Зависимости: Поведение и визуальные контракты блоков 2–7 зафиксированы тестами
   - Критерии входа: Есть измеримые hotspots сложности или дублирования; Characterization, visual и accessibility tests защищают текущее принятое поведение; Каждый refactor имеет ограниченный scope и не является скрытым rewrite
   - Выходные доказательства: Рефакторинг ограничен доказанными hotspots и не превращён в полный rewrite; Поведение, accessibility и visual regression остаются зелёными; Сложность и дубли измеримо снижены; новые абстракции имеют реальных потребителей
   - GitHub-процесс: Backlog Issue с измеримой причиной → малые refactor PR → regression evidence → review и merge без функционального scope creep.
9. **Финальная проверка совета и решение о пилоте** (`block-9-final-council-verification`) — не перечислены
   - Цель: Повторить независимый полный аудит собранного release candidate и принять детерминированное решение DEMO/PILOT/NO-GO.
   - Охват: All mandatory perspectives, regression evidence, residual risk, operating readiness, user acceptance and launch decision.
   - Обязательные перспективы: `all-mandatory-council-perspectives`
   - Зависимости: Exit criteria блоков 1–8 приняты и доступны в GitHub
   - Критерии входа: Release candidate развёрнут на staging из чистой среды; Все GitHub Issues/PR/evidence связаны с RAF и exact release SHA; Назначены владельцы остаточных рисков и участники независимой проверки
   - Выходные доказательства: Новый независимый аудит не имеет незакрытых P0/P1; Блок 2 сохраняет оценку ≥9/10 и визуальные доказательства после интеграции; Pilot checklist, data protection, operations, rollback и user acceptance приняты; Council Decision фиксирует GO, CONDITIONAL GO или NO-GO, остаточные риски и владельцев
   - GitHub-процесс: Release-candidate PR → независимый повторный совет → финальный audit report и Council Decision → merge/tag только при GO или формально принятом CONDITIONAL GO.

## План реализации принятых решений

### TASK-001 — RAF-PRIV-001 — APPROVED

- Блок: `block-1-decisions-and-baseline`
- Совет-владелец: `security`
- Действие: В DEMO отключить изменение phone или разрешить только явно зарезервированные synthetic fixtures; заменить free-text reason/comment на кодированные варианты там, где текст не обязателен. На оставшихся полях дать явный notice и server-side защиту.
- Acceptance evidence: Real-like fixtures are rejected and absent from database, exports, logs and backups; D1 privacy scan passes.
- Оценка усилий: 2–4 рабочих дня плюс privacy incident review данных
- Источники: privacy-specialist#1

### TASK-002 — RAF-PROD-002 — APPROVED

- Блок: `block-1-decisions-and-baseline`
- Совет-владелец: `product`
- Действие: Создать одностраничный Pilot Charter до любых реальных данных: accountable owner, одна точка/когорта/период, baseline существующего процесса, 5–8 outcome и guardrail metrics, источники, целевые/stop thresholds, ежедневный владелец разбора и дата go/no-go. Минимальный набор.
- Acceptance evidence: Signed charter names cohort, 5–8 metrics, thresholds and owners and yields a dated evidence-backed go/no-go.
- Оценка усилий: 2–4 рабочих дня с владельцами процесса; сбор baseline — 1–2 недели в shadow mode
- Источники: product-manager#4

### TASK-003 — RAF-QA-005 — APPROVED

- Блок: `block-1-decisions-and-baseline`
- Совет-владелец: `qa-operations`
- Действие: Хранить versioned trace manifest со stable BR/DEC/API/UX ID, risk, positive и negative test ID, expected result, immutable evidence URL, commit и artifact digest, environment/device, owner, expiry и явным GAP. CI проверяет ссылки и freshness; DEMO exit/pilot entry подписываются только против exact release SHA, а просроченный evidence автоматически возвращается в owned GAP.
- Acceptance evidence: Every mandatory decision maps to positive/negative evidence or an owned GAP; DEMO/pilot gates are signed against release SHA.
- Оценка усилий: 3-6 инженерных/QA дней для baseline matrix; далее поддержка в каждом PR
- Источники: devils-advocate#6, qa-lead#6

### TASK-004 — RAF-OPS-005 — APPROVED

- Блок: `block-1-decisions-and-baseline`
- Совет-владелец: `engineering`
- Действие: Жёстко отключить endpoint вне demo mode. Для DEMO добавить maintenance lock/generation fence и fault-injection/concurrency test; безопаснее готовить и валидировать новый snapshot до переключения binding.
- Acceptance evidence: The route is unreachable outside DEMO; fault/concurrency tests never expose partially deleted or seeded state.
- Оценка усилий: 3–6 дней для DEMO fence; 8–15 дней плюс инфраструктура для pilot backup/restore
- Источники: software-architect#5

### TASK-005 — RAF-PROD-005 — APPROVED

- Блок: `block-1-decisions-and-baseline`
- Совет-владелец: `product`
- Действие: Понизить RAF-PROD-005 до P2 program-governance и использовать его как индекс, не дополнительный blocker: thin pilot scope, non-goals, assumptions, owner/due date и ссылки на каждый конкретный RAF gate. Порядок остаётся DEMO truth→Pilot Charter/decisions→service flows→technical P1 gates→shadow/limited pilot; go/no-go запрещён, пока любой индексированный P1 не закрыт доказательством или явным owner decision там, где это допустимо.
- Acceptance evidence: A signed dependency map and thin pilot scope name owners, non-goals, blocking assumptions and go/no-go evidence.
- Оценка усилий: 1–3 рабочих дня на dependency map и переприоритизацию; реализация идёт отдельными принятыми блоками
- Источники: devils-advocate#1, product-manager#6

### TASK-006 — RAF-UI-002 — APPROVED

- Блок: `block-2-ux-ui-design`
- Совет-владелец: `design`
- Действие: Убрать прямое принятие решения из компактной строки. Нажатие должно открывать существующий подробный review с полным «Было → Станет», сотрудником, датами и последствиями; финальные кнопки — видимые текстовые, минимум 44×44px, разнесённые и с уникальными accessible names.
- Acceptance evidence: Accessible names are unique, targets 44×44, duplicate submit is blocked, and consequence-aware confirmation/undo is tested.
- Оценка усилий: Небольшой–средний: 2–4 дня на переиспользование review, размеры controls и E2E.
- Источники: ui-design-system#2, ux-accessibility#1

### TASK-007 — RAF-A11Y-003 — APPROVED

- Блок: `block-2-ux-ui-design`
- Совет-владелец: `design`
- Действие: Сохранить scanner/input focus contract; success/duplicate объявлять один раз через polite status, denial/error — через assertive alert. Последний результат оставлять доступным в журнале и по явной команде открывать детали; автоочистку приостанавливать при focus/hover/AT interaction и дать pause/continue control. Acceptance совместно проверяет HID scanning, keyboard и screen reader: нет повторного announcement, focus loss или недоступного результата.
- Acceptance evidence: Success, duplicate, denial and error are announced once; focus lands correctly; timeout pause/continue is tested.
- Оценка усилий: Небольшой–средний: 2–4 дня на state/focus feedback и тесты.
- Источники: ux-accessibility#6

### TASK-008 — RAF-A11Y-002 — APPROVED

- Блок: `block-2-ux-ui-design`
- Совет-владелец: `design`
- Действие: В закрытом состоянии unmount sidebar либо применять inert и aria-hidden с гарантированным исключением controls из tab order. Кнопке меню добавить aria-expanded/aria-controls.
- Acceptance evidence: Closed drawer has no tab stops/landmark exposure; aria-expanded and focus lifecycle pass keyboard tests.
- Оценка усилий: Небольшой: 1–3 дня на drawer primitive и тесты.
- Источники: ux-accessibility#4

### TASK-009 — RAF-PROD-003 — APPROVED

- Блок: `block-2-ux-ui-design`
- Совет-владелец: `product`
- Действие: Сохранить фиксированный seed, но на всех executive/operator/НС экранах показывать «Сценарий на 10.08.2026 · синтетические данные»; заменить «сегодня/живые/фактические/актуально» на точное «server-backed DEMO» или фактическое значение источника. Создать три golden journeys с.
- Acceptance evidence: All screens/exports show scenario date and synthetic status; one BusinessClock drives date logic; false current/immutable labels are absent.
- Оценка усилий: 3–5 рабочих дней на микрокопию, demo contract и три сквозных сценария; диагностика упавшего теста отдельно
- Источники: devils-advocate#2, product-manager#5, ux-architect#3

### TASK-010 — RAF-UX-001 — APPROVED

- Блок: `block-2-ux-ui-design`
- Совет-владелец: `design`
- Действие: Ввести общий контракт async-state: initial-loading, refreshing-with-last-good-data, partial-error, blocking-error, verified-empty. Никогда не подставлять бизнес-значение вместо неизвестного.
- Acceptance evidence: Every endpoint failure shows unavailable/partial, last-updated and retry; unknown never becomes a valid zero/online state.
- Оценка усилий: Средний: 3–5 дней на общий компонент состояния, внедрение в критичные экраны и негативные E2E.
- Источники: ui-design-system#4, ux-accessibility#2, ux-architect#2

### TASK-011 — RAF-A11Y-001 — APPROVED

- Блок: `block-2-ux-ui-design`
- Совет-владелец: `design`
- Действие: Инвентаризировать overlays по типу. ModalDialog: aria-labelledby/aria-describedby, deterministic initial focus, containment/inert background, Escape с busy guard и возврат trigger. Popover/MenuSurface: связь с trigger, предсказуемый reading/tab order, Escape/outside close и return focus без обязательного trap. Keyboard E2E для каждого экземпляра проверяет open, task-appropriate focus, traversal, submit/cancel/error и return.
- Acceptance evidence: Keyboard E2E covers open, initial focus, traversal, submit, cancel, Escape and return for every overlay.
- Оценка усилий: Средний: 3–5 дней на primitive, миграцию и проверки.
- Источники: frontend-engineer#5, ui-design-system#3, ux-accessibility#5, ux-architect#6

### TASK-012 — RAF-UX-002 — EXPERIMENT

- Блок: `block-2-ux-ui-design`
- Совет-владелец: `design`
- Действие: Сначала составить per-role task inventory и проверить его с НС/руководителем в складском контексте; затем оставить persistent только подтверждённые high-frequency/urgent destinations, остальные поместить в доступный role hub/«Ещё» с context links из dashboard/notifications. Shift+click заменить явным touch range flow. Acceptance: journeys на 360/390/768px завершаются без скрытого horizontal discovery, keyboard-only action, потери back/resume или пропуска срочной задачи.
- Acceptance evidence: Role journeys pass at 360/390/768 px with no required horizontal scroll or keyboard-only range action.
- Оценка усилий: Средний–крупный: 4–7 дней с исследованием приоритетов, адаптацией IA и E2E.
- Источники: ui-design-system#6, ux-architect#4

### TASK-013 — RAF-UI-001 — APPROVED

- Блок: `block-2-ux-ui-design`
- Совет-владелец: `design`
- Действие: Убрать жёсткий глобальный минимум шрифта и разделить remediation inventory: (A) P1 — подтверждённые нарушения в login, approval/revoke, QR/scanner и иных критичных journeys; (B) P2 — системная типографика/плотность без blocker. Для каждой записи измерять text contrast ≥4.5:1, non-text/focus ≥3:1, 200% zoom/reflow и forced colors; внутренний warehouse target 44×44 сохранять для ключевых controls, с документированными исключениями и альтернативным detail view для плотных матриц.
- Acceptance evidence: Text contrast ≥4.5:1, UI/focus ≥3:1, targets 44×44 CSS px; 200% zoom and forced-colors pass.
- Оценка усилий: 5–8 рабочих дней на токены, миграцию критичных экранов и автоматизированную проверку
- Источники: frontend-engineer#4, ui-design-system#1, ux-accessibility#3, ux-architect#5

### TASK-014 — RAF-QA-007 — APPROVED

- Блок: `block-2-ux-ui-design`
- Совет-владелец: `qa-operations`
- Действие: Зафиксировать применимый стандарт и support AT matrix (как минимум рассмотреть WCAG 2.2 AA). Запускать axe/эквивалент на основных экранах и состояниях всех ролей; вручную пройти полные journeys только клавиатурой, NVDA+Chrome и VoiceOver+Safari либо утверждёнными корпоративными.
- Acceptance evidence: Zero critical/serious automated violations and keyboard blockers; reviewed manual AT/zoom report covers all roles.
- Оценка усилий: 1–2 спринта на первый аудит и исправления; automated scan и ручной checklist затем входят в каждый релиз
- Источники: qa-experience-performance#6

### TASK-015 — RAF-UI-003 — APPROVED

- Блок: `block-2-ux-ui-design`
- Совет-владелец: `design`
- Действие: После требуемого Council Decision сначала механически устранить undefined tokens и точные дубли, затем консолидировать реально повторяемые Button/IconButton, Field, Status, Modal/Popover, AsyncState, Panel и DataTable styles в текущей системе. Разносить CSS по feature layers только при затронутом изменении, не менять visual identity; acceptance — zero undefined variables, style lint и reviewed key-state screenshots без незапланированного visual delta.
- Acceptance evidence: Recorded Council Decision defines tokens/primitives; no undefined vars remain; lint and key-state visual regressions pass.
- Оценка усилий: 8–12 рабочих дней поэтапно, без остановки функциональной разработки
- Источники: simplicity-advocate#6, ui-design-system#5

### TASK-016 — RAF-BI-003 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `data-ai`
- Действие: Создать metric dictionary с владельцем, grain, числителем, знаменателем, исключениями, timezone и обработкой null/zero. «В смене» считать COUNT(DISTINCT employeeId), а overtime показывать отдельным числом записей/людей.
- Acceptance evidence: Tests prove distinct-person counting, approved critical classification and explicit null/empty behavior.
- Оценка усилий: 2–4 рабочих дня после решения владельца метрик
- Источники: data-bi-analyst#5

### TASK-017 — RAF-DATA-002 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `engineering`
- Действие: Сделать read-path чистым. Шаблонные смены либо вычислять как view без записи, либо материализовать отдельной идемпотентной командой с template_version.
- Acceptance evidence: Repeated GET produces zero writes and preserves overrides; explicit materialization is idempotent under retry/concurrency.
- Оценка усилий: 3–6 рабочих дней
- Источники: database-data-engineer#2, simplicity-advocate#2

### TASK-018 — RAF-BI-001 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `data-ai`
- Действие: Утвердить зерно метрики заказа и считать спрос по правам на питание на дату обслуживания: отдельно показать базовые, overtime и ручные additional права, исключая отменённые/отозванные по согласованному правилу. Вместо clamp вывести signed variance/«выдано сверх плана».
- Acceptance evidence: Base, overtime and additional-right fixtures reconcile to the displayed order total; variance remains signed.
- Оценка усилий: 3–5 рабочих дней на доменное определение, запросы, UI/экспорт и интеграционные тесты
- Источники: data-bi-analyst#1

### TASK-019 — RAF-DATA-005 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `data-ai`
- Действие: Разделить preview и export: preview должен возвращать totalCount/returnedCount/truncated/cursor, а выгрузка — потоково или пакетно включать все строки либо завершаться явной ошибкой. Summary считать отдельными aggregate queries по полному набору.
- Acceptance evidence: 301/501-row fixtures export fully; preview reports total, returned, truncated and cursor values.
- Оценка усилий: 3–6 рабочих дней, включая API-контракт, UI предупреждения и объёмные интеграционные тесты
- Источники: data-bi-analyst#2, database-data-engineer#6

### TASK-020 — RAF-SIM-001 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `adversarial`
- Действие: Сохранить текущие API и UI, но выделить небольшой набор доменных команд issuePermanent, reissuePermanent, issueTemporary, addEntitlement, blockMeal, cancelIssue. Команды должны владеть проверками, транзакцией и audit, а route handlers — scope, HTTP validation и представлением.
- Acceptance evidence: All role/API entry points use the same commands and pass identical success, retry, conflict and denial contracts.
- Оценка усилий: 5–8 рабочих дней поэтапно, начиная с permanent/temporary issuance
- Источники: simplicity-advocate#3

### TASK-021 — RAF-BI-004 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `data-ai`
- Действие: Показывать overtime-часовку по датам отдельной строкой/колонкой или объединённой ячейкой с явной расшифровкой primary+overtime; отдельно определить plan/fact overtime. Добавить инвариант: сумма видимой детализации равна строковому и общему итогу для CSV, Excel и JSON во всех.
- Acceptance evidence: Visible details sum exactly to totals for boundary fixtures in JSON, CSV and XLSX.
- Оценка усилий: 2–4 рабочих дня на формат, экспорт и интеграционные проверки
- Источники: data-bi-analyst#6

### TASK-022 — RAF-ARCH-001 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `engineering`
- Действие: Ввести application-service/unit-of-work для каждого критичного сценария. Решение по заявке, доменные эффекты, уведомление/outbox и аудит выполнять одним атомарным batch.
- Acceptance evidence: Fault injection at each step gives complete rollback or a resumable operation with a complete correlated audit/outbox.
- Оценка усилий: 7–12 рабочих дней
- Источники: application-security#4, database-data-engineer#4, software-architect#1

### TASK-023 — RAF-DATA-004 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `engineering`
- Действие: Ввести effective-dated assignment/status dimension либо снапшоты team_id, job_title/position_id и eligibility_reason на момент смены/entitlement/event. Для фактов использовать event/shift team, а не текущую карточку; разделить отчёты current-state и as-of.
- Acceptance evidence: Transfer/profile-change fixtures do not change closed-period team totals or access scope.
- Оценка усилий: 8–15 рабочих дней
- Источники: data-bi-analyst#3, database-data-engineer#5

### TASK-024 — RAF-DATA-003 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `engineering`
- Действие: В block-2 утвердить state machine issue→active→reversed и реализовать отдельный meal_claims (или эквивалентный current-state record) с entitlement_id, active/reversed, version и storage-level uniqueness только для active claim; meal_events оставить append-only, связав reversal_event_id с исходной выдачей. Cancel атомарно закрывает active claim, создаёт reversal event и освобождает entitlement по утверждённому правилу. Acceptance: issue→cancel→reissue succeeds exactly once; two cancels, two reissues и scan/cancel race дают один детерминированный итог; historical totals сохраняют исходную выдачу и её reversal.
- Acceptance evidence: Issue→cancel→reissue succeeds exactly once under policy; repeated/concurrent cancel and scan stay consistent.
- Оценка усилий: 3–6 рабочих дней
- Источники: database-data-engineer#3

### TASK-025 — RAF-DATA-001 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `engineering`
- Действие: Сформировать один канонический migration ledger, устранить конфликт ordinal 0002 и зафиксировать baseline текущей схемы. Миграции выполнять отдельным release step с CI-сценариями empty→latest, N-1→latest, schema diff и forward/rollback rehearsal; runtime должен только проверять.
- Acceptance evidence: CI proves empty→latest, N-1→latest, interrupted/retried migration, schema diff and roll-forward rehearsal.
- Оценка усилий: 7–12 рабочих дней плюс инфраструктура backup
- Источники: database-data-engineer#1, operations-release#2, simplicity-advocate#1, software-architect#2, devils-advocate#4

### TASK-026 — RAF-BI-002 — APPROVED

- Блок: `block-3-domain-data-integrity`
- Совет-владелец: `data-ai`
- Действие: Для каждой выгрузки формировать компактный manifest: reportId, generatedAt/dataCutoff, timezone/service-day rule, filters/scope, source и formula versions, row counts и SHA-256. Live view при изменении источников получает новую revision и ссылку на superseded report. Полный immutable snapshot хранить только для formally published decision/order по утверждённым retention, access и legal-hold правилам; warehouse вводить лишь при отдельном доказанном требовании.
- Acceptance evidence: A prior export remains uniquely identifiable and reproducible after later mutations, or records an explicit approved revision.
- Оценка усилий: 5–10 рабочих дней для manifest и ревизий; хранение полных снимков может потребовать отдельного решения архитектуры/retention
- Источники: data-bi-analyst#4

### TASK-027 — RAF-IAM-004 — APPROVED

- Блок: `block-4-pilot-trust-boundary`
- Совет-владелец: `security`
- Действие: Cookie на клиенте можно очистить fail-safe, но API должен вернуть явный 503/incomplete logout, записать/поставить в очередь retry и предложить пользователю повторить отзыв всех сессий. Для pilot добавить account/session revocation epoch либо denylist cache, позволяющий.
- Acceptance evidence: Storage/network failure never shows success; the old token is unusable or logout is explicitly incomplete; remote revoke clears the shell.
- Оценка усилий: 1-3 инженерных дня; до 5 дней с revocation epoch/retry
- Источники: frontend-engineer#1, iam-specialist#4

### TASK-028 — RAF-IAM-002 — APPROVED

- Блок: `block-4-pilot-trust-boundary`
- Совет-владелец: `security`
- Действие: Сделать claim кода единственным условием всей операции: атомарный UPDATE/transaction должен проверить exactly-one changed row до изменения account и выдачи session. Добавить idempotency/nonce, единообразный внешний ответ, лимиты на code+employee+source/gateway и security alert.
- Acceptance evidence: Two simultaneous activation requests yield exactly one success, one final password and one valid session; the loser changes no state.
- Оценка усилий: 2-4 инженерных дня
- Источники: application-security#1, iam-specialist#2

### TASK-029 — RAF-IAM-003 — APPROVED

- Блок: `block-4-pilot-trust-boundary`
- Совет-владелец: `security`
- Действие: Заменить snapshot update на атомарный SQL increment/conditional lock с одним серверным временем и проверяемым результатом; определить окно и разблокировку как явный state machine. Перед пилотом добавить IdP/gateway/WAF throttling по account, source и поведенческому сигналу без.
- Acceptance evidence: One hundred parallel failures throttle at the threshold; gateway tests cover route, account, source and global limits.
- Оценка усилий: 1-3 инженерных дня для D1-механики; 2-5 дней для pilot gateway policy
- Источники: application-security#5, iam-specialist#3

### TASK-030 — RAF-PRIV-003 — APPROVED

- Блок: `block-4-pilot-trust-boundary`
- Совет-владелец: `security`
- Действие: Разделить API DTO и permissions на schedule, contact, HR eligibility, meal administration и security; по умолчанию возвращать минимум. Для руководителя линии заменить точный hrStatus на целевой eligibility/absence code, если более детальный код не доказанно необходим; свободные.
- Acceptance evidence: Role DTO snapshots prove sensitive fields absent without explicit permission and recorded purpose.
- Оценка усилий: 1–2 спринта с пересмотром role model
- Источники: privacy-specialist#3

### TASK-031 — RAF-IAM-006 — APPROVED

- Блок: `block-4-pilot-trust-boundary`
- Совет-владелец: `security`
- Действие: Сделать grant идемпотентной доменной командой с каноническим grant key/version и enforceable DB uniqueness либо сериализованной транзакцией. Revoke должен атомарно закрывать все эквивалентные активные grants, увеличивать role/account authorization version и.
- Acceptance evidence: Concurrent identical grants leave one active record; one revoke removes permission from all sessions.
- Оценка усилий: 3-6 инженерных дней с миграцией и конкурентными тестами
- Источники: iam-specialist#6

### TASK-032 — RAF-SEC-001 — APPROVED

- Блок: `block-4-pilot-trust-boundary`
- Совет-владелец: `security`
- Действие: В report-only режиме собрать необходимые origins, затем включить явный default-src 'none'/'self', nonce- или hash-based script-src, узкие connect/img/style/font и environment-specific frame-ancestors. Добавить integration-тест заголовков и DAST в pilot gate; не допускать.
- Acceptance evidence: A reviewed report-only inventory precedes enforced CSP; negative header/DAST tests reject unsafe script, frame and connection sources.
- Оценка усилий: 2–4 рабочих дня плюс цикл report-only
- Источники: application-security#6

### TASK-033 — RAF-AUDIT-001 — APPROVED

- Блок: `block-4-pilot-trust-boundary`
- Совет-владелец: `engineering`
- Действие: Немедленно заменить DEMO copy на «resettable scenario audit». Для pilot: (1) вместе с доменной мутацией атомарно записывать minimal transactional outbox event; (2) утвердить event schema с pseudonymous references, purpose, access separation, retention, deletion/anonymization и legal-hold rules; (3) доставлять в один approved managed append-only sink с acknowledgement, monotonic sequence/gap alarm, observable lag и reconciliation; (4) вычислять critical classification из event type/severity, не из константы. Не строить bespoke blockchain/hash-chain; добавлять cryptographic chaining только если выбранный sink или утверждённый compliance contract не даёт требуемого tamper/gap evidence.
- Acceptance evidence: Copy is truthful; an external append-only sink detects gaps/mutation, applies retention and computes event classification.
- Оценка усилий: 8–15 рабочих дней плюс инфраструктура
- Источники: legal-compliance#5, software-architect#4

### TASK-034 — RAF-IAM-005 — APPROVED

- Блок: `block-4-pilot-trust-boundary`
- Совет-владелец: `security`
- Действие: Сохранить P1 pilot gate. Ввести auth_time, acr/amr, credential_version и authorization_version; reset, grant, revoke, restore и security/identifiable export обязаны server-side требовать recent step-up с approved strength и отклонять pre-grant/stale bearer sessions. До реализации owner утверждает action-policy matrix: допустимый auth age по действию, required acr/amr, где нужен dual approval, break-glass и post-event review. Не передавать новую credential через сессию инициатора. Acceptance отдельно доказывает stale-session denial, successful approved step-up, replay rejection и выбранные dual-approval/break-glass paths.
- Acceptance evidence: A pre-grant or stolen session cannot elevate; reset, grant, revoke and restore reject requests without fresh step-up.
- Оценка усилий: 8-15 инженерных дней после выбора корпоративного IdP и внешнего канала
- Источники: application-security#2, iam-specialist#5

### TASK-035 — RAF-ARCH-002 — APPROVED

- Блок: `block-4-pilot-trust-boundary`
- Совет-владелец: `engineering`
- Действие: Фаза 1, обязательный block-3 gate: отдельные pilot artifact/project/database/credentials; pilot build не содержит DEMO login/seed/restore/scenario routes и отвечает 404 на DEMO paths; startup fail closed при signed mode/data-class/binding marker mismatch; negative deployment test проверяет route and binding inventory. Фаза 2: после owner selection каждого реального IdP, HR source, AuditSink, BlobStorage или notification channel извлекать только соответствующий узкий adapter за characterization/contract tests. Не создавать общий integration framework или неиспользуемые ports заранее.
- Acceptance evidence: Pilot uses separate artifact/project/database/credentials, returns 404 for DEMO routes, contains no seed accounts, and fails startup on mode-marker mismatch.
- Оценка усилий: 10–20 рабочих дней поэтапно
- Источники: application-security#3, frontend-engineer#2, operations-release#3, privacy-specialist#6, software-architect#3

### TASK-036 — RAF-IAM-001 — APPROVED

- Блок: `block-4-pilot-trust-boundary`
- Совет-владелец: `security`
- Действие: До пилота ввести provider-independent IdentityProvider/WorkforceDirectory boundary: уникальный ключ issuer+subject и стабильный HR employee ID, утверждённый mapping групп в роли/зоны, event-driven и периодическое reconciliation provisioning/deprovisioning, fail-closed при.
- Acceptance evidence: IdP+HR mapping is tested; disablement revokes within SLA, reconciliation reports drift, and pilot blocks local DEMO authentication.
- Оценка усилий: 15-25 инженерных дней плюс согласование и настройка корпоративного IdP/HR/ИБ
- Источники: iam-specialist#1

### TASK-037 — RAF-OPS-001 — APPROVED

- Блок: `block-5-warehouse-service-workflow`
- Совет-владелец: `product`
- Действие: Создать блок «Рабочее место и непрерывность точки»: индивидуальная/kiosk identity policy, открытие–handover–закрытие смены, spare scanner/device, резервный канал связи, support owner/SLA и сценарии phone unavailable. Сохранить DEC-004 до отдельного решения: либо обеспечить.
- Acceptance evidence: Network/5xx/lost-response game day causes no double issue and records bounded result/lookup, escalation and reconciliation.
- Оценка усилий: 5–8 дней на service blueprint, регламент и полевой прогон; техническое резервирование оценивается отдельно
- Источники: devils-advocate#3, product-manager#2, qa-experience-performance#3

### TASK-038 — RAF-ARCH-003 — APPROVED

- Блок: `block-6-platform-release-operations`
- Совет-владелец: `engineering`
- Действие: Для текущего DEMO немедленно запретить arbitrary/user-provided uploads server-side и разрешить только versioned synthetic built-in assets с size/type allowlist; UI и API test должны отклонять иной файл. До первого pilot или недоверенного upload внедрить BlobStorage adapter: D1 хранит object id/hash/metadata/status, list endpoints не возвращают body; upload проверяет size, magic bytes, decode, malware scan и quarantine/approved/rejected lifecycle. Acceptance выполняется на spoofed MIME, malicious fixture, oversized file, quarantined delivery denial и metadata-only listing.
- Acceptance evidence: Spoofed/malicious uploads are rejected or quarantined; D1 stores metadata only and list responses exclude image bodies.
- Оценка усилий: 5–10 рабочих дней плюс инфраструктура
- Источники: software-architect#6

### TASK-039 — RAF-OPS-004 — APPROVED

- Блок: `block-6-platform-release-operations`
- Совет-владелец: `qa-operations`
- Действие: До ограниченного пилота утвердить RACI/on-call и поддержку по уровням severity с 24/7 или согласованным покрытием смены, внешними контактами, response targets и правом остановить rollout. Подготовить короткие runbooks: Worker rollback, D1 degradation/restore, failed migration.
- Acceptance evidence: Signed RACI and reachable escalation exist; a timed exercise demonstrates detection through recovery and communication.
- Оценка усилий: 1 спринт на RACI/runbooks/training плюс 1–2 дня на tabletop и recovery game day
- Источники: operations-release#6

### TASK-040 — RAF-OPS-002 — APPROVED

- Блок: `block-6-platform-release-operations`
- Совет-владелец: `qa-operations`
- Действие: Владелец операции утверждает классы данных, retention, RPO/RTO и роли доступа. Реализовать encrypted independent backup с мониторингом и recovery point перед migration/deploy; затем восстановить его в изолированный контур и проверить integrity, golden reads, permissions и измеренное время. Только успешный drill закрывает RAF-OPS-002; DEMO reset не считается backup.
- Acceptance evidence: An encrypted independent backup restores in isolation within RTO/RPO and passes integrity and golden-read checks.
- Оценка усилий: 1–2 спринта на политику и автоматизацию, затем регулярный квартальный или согласованный restore drill
- Источники: operations-release#4

### TASK-041 — RAF-OPS-003 — APPROVED

- Блок: `block-6-platform-release-operations`
- Совет-владелец: `qa-operations`
- Действие: Первый pilot gate: redacted structured logs с request/correlation/operation ID, SLIs/SLO и простые alerts/synthetic probes для login/session, employee home, meal scan и schedule mutation; зафиксировать baseline и error budgets. Reports, security events, distributed tracing и расширенные dashboards добавлять по подтверждённому pilot scope и инцидентам, без преждевременной observability-платформизации.
- Acceptance evidence: Redacted correlated telemetry, dashboards, alerts and synthetic paths measure approved SLO/error budget.
- Оценка усилий: 1–2 спринта на telemetry contract, dashboards, alerts и synthetic monitors; tuning продолжается в пилоте
- Источники: operations-release#5

### TASK-042 — RAF-REL-001 — APPROVED

- Блок: `block-6-platform-release-operations`
- Совет-владелец: `qa-operations`
- Действие: В защищённом workflow один раз собирать immutable artifact через pinned runtime и npm ci; manifest связывает commit, lock digest, artifact hash, migration version, checks и approvals. Продвигать те же bytes между раздельными DEMO/staging/pilot projects и DB bindings, запретить rebuild/bypass, выполнить post-deploy smoke и rollback rehearsal по тому же manifest.
- Acceptance evidence: Manifest ties commit, artifact digest, dependencies, checks, approvals, environment, smoke and rollback to promoted bytes.
- Оценка усилий: 1–2 спринта на environments, release manifest, deploy/smoke/rollback automation и branch protection
- Источники: operations-release#1, qa-lead#5

### TASK-043 — RAF-QA-002 — APPROVED

- Блок: `block-7-quality-performance-assurance`
- Совет-владелец: `qa-operations`
- Действие: Разбить файл на независимые suites по auth/scope, directory, roles/transfer, meals/QR, reports/import, sessions и restore. Каждая suite должна создавать свою in-memory D1 из версии fixture и очищаться в afterEach; общие login/request helpers вынести без общего mutable state.
- Acceptance evidence: When one suite is intentionally failed, unrelated auth, authorization, schedule, meal and audit suites still run.
- Оценка усилий: 4-7 инженерных дней
- Источники: qa-lead#2

### TASK-044 — RAF-QA-004 — APPROVED

- Блок: `block-7-quality-performance-assurance`
- Совет-владелец: `qa-operations`
- Действие: Установить dual gate. DEMO: зелёный critical smoke и опубликованный список непокрытых рисков. Pilot: настоящие UI happy+negative+retry/recovery journeys с server effect, начиная с operator scan/lost response, supervisor request/approval или transfer, manager schedule/timesheet mutation и employee QR/session recovery; затем расширять по pilot scope и дефектам.
- Acceptance evidence: Role UI journeys verify rendered state, server effect, denial, retry and recovery for employee, supervisor, manager and operator.
- Оценка усилий: 8-14 инженерных дней для критического набора; device matrix уточняется после пилотного оборудования
- Источники: frontend-engineer#6, qa-experience-performance#2, qa-lead#4

### TASK-045 — RAF-QA-003 — APPROVED

- Блок: `block-7-quality-performance-assurance`
- Совет-владелец: `qa-operations`
- Действие: Сохранить static checks только как дешёвый lint-layer, но для каждого обязательного DEC/бизнес-инварианта добавить API/domain integration contract: positive, wrong-role/wrong-team, boundary, malformed input, replay, concurrent request и storage failure/rollback. Критерий:.
- Acceptance evidence: Runtime-branch mutations are caught by positive, negative, boundary, replay, concurrency and storage-failure tests.
- Оценка усилий: 8-15 инженерных дней поэтапно, начиная с auth/roles/transfer/restore
- Источники: qa-lead#3

### TASK-046 — RAF-PERF-001 — EXPERIMENT

- Блок: `block-7-quality-performance-assurance`
- Совет-владелец: `qa-operations`
- Действие: Сначала зафиксировать support device/network и peak workload, затем снять cold/warm baseline для login/home, QR open, scan round-trip, schedule matrix и export, публикуя bundle, p50/p95/p99 и error rate. Для DEMO gate достаточно baseline и owned gaps; до pilot Operations утверждает thresholds и concurrency/data profile, после чего staged scan/report load обязан их пройти.
- Acceptance evidence: Release evidence reports bundle and p50/p95/p99/error rates; staged scan/report load meets approved budgets.
- Оценка усилий: 1–2 спринта на budgets, instrumentation, bundle split и первый load profile; дальнейшее наблюдение постоянно
- Источники: qa-experience-performance#4

### TASK-047 — RAF-SIM-002 — APPROVED

- Блок: `block-8-code-simplicity-backlog`
- Совет-владелец: `adversarial`
- Действие: Создать один небольшой shared contract module только для критичных auth, schedule mutation и meal/QR request/response. Для каждой переносимой endpoint-группы схема или узкий hand-written guard выполняет runtime parse, из него выводится TypeScript type, а positive/negative contract tests должны падать при incompatible nullable/enum/error-shape drift. Мигрировать endpoint-by-endpoint; не вводить тотальную codegen, новый API framework или schemas для низкорисковых read routes без отдельного evidence.
- Acceptance evidence: Critical auth, schedule and meal request/response schema tests fail on incompatible drift.
- Оценка усилий: 5–9 рабочих дней по критичным endpoint-группам
- Источники: simplicity-advocate#5

## Противоречия председателя

- Техническая DEMO-основа воспроизводится по lint/build/artifact/E2E, но общий test gate не зелёный: RAF-QA-001 сохраняет открытым выбор между total seed и currently visible, границами validFrom/validUntil и timezone.
- Интерфейс предъявляет авторитетные смыслы «табель», «заказ» и «завершить сессию», хотя official/payroll status, supplier lifecycle и server-side operator-session contract не утверждены (RAF-LEG-001, RAF-PROD-001, RAF-UX-003).
- Для DEMO полезен runtime APP_MODE seam, но для пилота он не заменяет раздельные artifacts, projects, credentials и data planes; эта граница сохранена в RAF-ARCH-002.
- Действующее решение запрещает offline-авторизацию, а операциям склада нужна непрерывность; RAF-OPS-001 оставляет ручной fallback только будущей альтернативой отдельного решения.
- Структурная сложность frontend доказана, но latency regression не измерена: поэтому RAF-FE-001 остаётся BACKLOG, RAF-PERF-001 — EXPERIMENT, а полный rewrite не обоснован.
- По severity UI/accessibility есть расхождения P1/P2; нормализация сохранила более строгую оценку и обе мотивации в RAF-UI-001, RAF-UI-002 и RAF-UX-001; это не превращает голосование в доказательство.

## Решения владельца

- RAF-LEG-001 (OWNER_DECISION): HR/Legal/Product должны определить, является ли «табель» официальным/payroll документом или только оперативным предварительным учётом; до решения UI и exports должны нести явный неофициальный статус.
- RAF-PROD-001 (OWNER_DECISION): выбрать между «Рекомендацией к заказу» с явным ручным handoff и цифровым жизненным циклом заказа draft→sent→confirmed→delivered; цифровой цикл допустим только при наблюдаемом acknowledgement поставщика.
- RAF-PROD-004 (OWNER_DECISION): утвердить field-authority matrix для критичных HR/warehouse/meal/role полей: system of record, sync, effective-date semantics, conflict rule, owner correction, audit и reconciliation.
- RAF-QA-001 (OWNER_DECISION): утвердить directory contract — total или currently visible, inclusivity validFrom/validUntil и timezone; лишь после этого фиксировать Clock/fixtures и expected count.
- RAF-QA-006 (OWNER_DECISION): утвердить корпоративную browser/device support matrix для desktop/mobile, реальных phone/kiosk, HID scanner и print/export; не расширять test scope за пределы утверждённой матрицы.
- RAF-UX-003 (OWNER_DECISION): выбрать individual или shared-kiosk operator-session contract и связанную server-side семантику finish/handover/re-login; после finish новые scan не должны авторизовываться без активной рабочей сессии.
- RAF-LEG-001: UI and exports call the feature a timesheet although official, payroll and dispute status is undefined.
- RAF-PROD-001: A recommendation is presented as an order although supplier submission, acknowledgement, delivery and reconciliation are undefined.
- RAF-PROD-004: Field authority, effective dates, conflict policy and accountability for employee, zone, manager and operator data are unresolved.
- RAF-QA-001: Baseline tests fail because a date-filtered visible count is asserted against total seed data tied to wall-clock behavior.
- RAF-QA-006: Coverage is Chromium-only and lacks approved visual baselines and representative scanner/printer/mobile hardware.
- RAF-UX-003: “Finish session” changes only local state/audit while the server can still authorize scans.

## Пробелы исследования

- RAF-PRIV-002 (NEEDS_RESEARCH): нет целостного data map/record of processing, связывающего поля и производные данные с целью, основанием, source of truth, controller/processor, получателями, retention/rights path и employee-monitoring/DPIA assessment.
- RAF-PRIV-004 (NEEDS_RESEARCH): не утверждены цель, основание, permissions и distribution controls для идентифицируемых meal/timekeeping exports; нужно отдельно проверить aggregated-by-default и контролируемую выдачу идентифицируемых отчётов.
- RAF-PRIV-005 (NEEDS_RESEARCH): нет end-to-end retention, expiry/anonymization/purge, legal-hold и rights/deletion workflow для дублируемых и исторических данных сотрудников с учётом dataset, purpose и юрисдикции.
- RAF-PRIV-002: No complete field inventory connects purpose, legal basis, controller/processor, owner and employee-monitoring assessment.
- RAF-PRIV-004: Detailed meal/time exports can expose employee-monitoring data without separate purpose, permission or distribution controls.
- RAF-PRIV-005: No end-to-end retention, purge, legal-hold or rights workflow covers duplicated and historical employee data.
- Независимая стадия содержит 86 исходных вопросов; они сохранены без потерь в `02-independent.json`.

## Сохранённые противоречия нормализации

- **Login abuse severity** (application-security#5, iam-specialist#3): P1 versus P2. Сохранение: Merged under RAF-IAM-003; stronger P1 retained and both rationales remain verbatim.
- **Historical attribution severity** (data-bi-analyst#3, database-data-engineer#5): P2 versus P1. Сохранение: Merged under RAF-DATA-004; stronger P1 retained and both scope/risk formulations remain verbatim.
- **DEMO restore severity** (operations-release#4, software-architect#5): P1 versus P2. Сохранение: Kept separate as RAF-OPS-002 (production backup/DR, P1) and RAF-OPS-005 (safe DEMO restore, P2); neither severity was collapsed.
- **Truthful DEMO language severity** (devils-advocate#2, product-manager#5, ux-architect#3): P1, P2 and P2. Сохранение: Merged under RAF-PROD-003; stronger P1 retained, while the BusinessClock and truthful labelling requirements remain in the shared acceptance contract.
- **Pilot qualification severity** (devils-advocate#1, product-manager#6): P1 versus P2. Сохранение: Merged under RAF-PROD-005; stronger P1 retained.
- **E2E coverage severity** (frontend-engineer#6, qa-experience-performance#2, qa-lead#4): P2, P1 and P2. Сохранение: Merged under RAF-QA-004; stronger P1 retained.
- **33/34 baseline diagnosis** (qa-experience-performance#1, qa-lead#1): The baseline reviewer leaves seed/contract/test ownership open; the QA lead provides concrete clock-coupling evidence. Сохранение: Merged under RAF-QA-001 without choosing the product contract; both claims and the requirement to confirm ownership before changing the assertion remain verbatim.
- **Release gate severity** (operations-release#1, qa-lead#5): P1 versus P2. Сохранение: Merged under RAF-REL-001; stronger P1 retained.
- **Client monolith performance claim** (frontend-engineer#3, qa-experience-performance#4, simplicity-advocate#4): Structural complexity is evidenced; actual latency regression is not measured. Сохранение: Kept separate: RAF-FE-001 retains structural maintainability evidence; RAF-PERF-001 retains the unmeasured bundle, latency and load-budget risk.
- **Typography and accessibility severity** (frontend-engineer#4, ui-design-system#1, ux-accessibility#3, ux-architect#5): One P1 and three P2 assessments. Сохранение: Merged under RAF-UI-001; stronger P1 retained.
- **Async-state severity** (ui-design-system#4, ux-accessibility#2, ux-architect#2): P2, P1 and P1. Сохранение: Merged under RAF-UX-001; stronger P1 retained.
- **Critical-action severity** (ui-design-system#2, ux-accessibility#1): P2 versus P1. Сохранение: Merged under RAF-UI-002; stronger P1 retained.
- **Runtime seam versus physical pilot separation** (application-security#3, frontend-engineer#2, operations-release#3, privacy-specialist#6, software-architect#3): A runtime APP_MODE seam is useful but several sources require separate artifacts, projects, credentials and data planes. Сохранение: RAF-ARCH-002 retains every recommendation; normalization does not reduce physical isolation to configuration alone.
- **No-offline decision versus manual continuity fallback** (devils-advocate#3, product-manager#2, qa-experience-performance#3): Current DEC forbids offline authorization; a controlled manual fallback is proposed only as a future decision alternative. Сохранение: RAF-OPS-001 retains the controlling no-offline rule and the conditional nature of any new fallback.
- **Composite pilot data-plane risk** (devils-advocate#4): Its unique migration-chain claim overlaps RAF-DATA-001; its DEMO-boundary clauses duplicate RAF-ARCH-002. Сохранение: Mapped to RAF-DATA-001 for the migration claim; boundary clauses are duplicate corroboration only and are not double-counted.
- **Corporate identity versus environment separation** (iam-specialist#1): It touches DEMO/pilot separation, but its core risk is identity lifecycle and deprovisioning. Сохранение: Kept as singleton RAF-IAM-001.
- **Official timekeeping status versus source-of-truth governance** (legal-compliance#2): It touches workforce authority but has distinct legal representation, correction and dispute controls. Сохранение: Kept as singleton RAF-LEG-001.
- **Incident ownership versus point-of-service continuity** (operations-release#6): It touches meal-point continuity but covers organization-wide incident ownership and out-of-band support. Сохранение: Kept as singleton RAF-OPS-004.
- **Accessibility evidence gate versus UI defects** (qa-experience-performance#6): It overlaps UI/accessibility findings but concerns whether accessibility was executed and evidenced, not a single underlying UI defect. Сохранение: Kept as singleton RAF-QA-007.
- **Hidden mobile drawer versus mobile information architecture** (ux-accessibility#4): It touches mobile navigation but the invisible duplicate tab order has a separate direct remediation. Сохранение: Kept as singleton RAF-A11Y-002.
- **Operator work session versus authentication logout** (ux-architect#1): It touches session lifecycle but concerns a distinct server-side operator-work-session state machine. Сохранение: Kept as singleton RAF-UX-003.

## Ограничения процесса

- Запрошенный provider `codex-cli`: **FAILED**. Fallback: Native isolated subagents following the same eight-stage protocol.
- Ошибка preflight: Codex CLI exists but cannot be started: [WinError 5] Отказано в доступе
- Независимые заявки сохранены отдельно до debate; сводный реестр не является новым доказательством.
- Из-за лимита native fallback 17 ролевых проходов выполнялись последовательно в четырёх переиспользуемых worker-контекстах. Blind Stage 2 не передавал peer findings, но статистическую независимость 17 отдельных model runtimes утверждать нельзя; голоса следует читать как коррелированное экспертное суждение.
- Проверялся зафиксированный commit и только явно перечисленные context paths.
- Полнота голосов проверена машинно: ровно один голос каждого участника по каждой RAF-находке.
- Решения вычислены `DecisionEngine`; председатель не менял routing, quorum, veto validity или итоговый статус.
- Этот отчёт фиксирует аудит, а не подтверждение реализации. Проверка остаётся `PENDING_IMPLEMENTATION`.

## Артефакты и трассируемость

- Request: `audits/20260822T040146-puls-v17-block0/01-request.json`
- Context: `audits/20260822T040146-puls-v17-block0/01-context.json`
- Routing: `audits/20260822T040146-puls-v17-block0/01-routing.json`
- Independent: `audits/20260822T040146-puls-v17-block0/02-independent.json` и `audits/20260822T040146-puls-v17-block0/02-independent/*.json`
- Canonical RAF: `audits/20260822T040146-puls-v17-block0/03-findings.json`
- Debate: `audits/20260822T040146-puls-v17-block0/04-debate.json` и `audits/20260822T040146-puls-v17-block0/04-debate/*.json`
- Counterarguments: `audits/20260822T040146-puls-v17-block0/05-counterarguments.json`
- Decisions and dissent: `audits/20260822T040146-puls-v17-block0/06-decisions.json`
- Implementation plan: `audits/20260822T040146-puls-v17-block0/07-implementation-plan.json`
- Verification contract: `audits/20260822T040146-puls-v17-block0/08-verification.json`
- Chairman: `audits/20260822T040146-puls-v17-block0/chairman.json`
