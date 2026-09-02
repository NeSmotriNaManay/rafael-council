# PULS private Cloudflare DEMO — implementation handoff

Product revision `519e15b` is stored in product PR 8. It prepares a separate,
mobile-first private DEMO perimeter but does not publish a Worker, create D1,
merge the final candidate, or alter the existing public route.

The implementation recheck led to four material corrections: isolated generated
artifacts, config-derived runtime tests, explicit mobile install-control tests,
and a full outer-cookie loss/re-entry lifecycle. Current local evidence is
65/65 unit/static/runtime, 55/55 base E2E, 18/18 acceptance across Chromium and
WebKit, production PWA 1/1, plus private runtime/browser PASS on both engines.

Publication remains blocked by RAF-ARCHIT-001 until the owner confirms Workers
Free. After that, create only the isolated D1/Worker, install secrets without
logging their values, run anonymous/authenticated HTTPS smoke checks, and obtain
physical-iPhone acceptance. This report preserves the veto and is not a release
approval.
