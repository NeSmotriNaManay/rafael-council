# Integration boundary (future)

Provider, GitHub, issue-tracker, CI, browser, logs, and telemetry adapters must expose read operations separately from writes. Any external write requires explicit operator authorization, an idempotency key, a dry-run preview, and an audit event.
