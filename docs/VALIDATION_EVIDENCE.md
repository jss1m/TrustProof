# Validation Evidence

Only executed results are listed. Date: 2026-08-17. Environment: Windows, Python 3.12.13 in project `.venv`, Node 24.19.0, pnpm 11.19.0, SQLite, Codex in-app Browser.

## Automated backend

Command:

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -p no:cov --tb=short
```

Latest competition-preparation run: `34 passed in 5.57s`.

Earlier failures and fixes:

- Evidence JSON contained a non-serializable datetime: converted collection time to ISO-8601; retested golden flow.
- Foreign-key checks exposed dependent rows flushing before Incident: flushed the parent first; retested with FK enforcement.
- Limited historical coverage incorrectly produced LOW confidence: separated partial-history MEDIUM from hash/indirect/stale LOW; retested.
- React lint rejected synchronous effect state updates: scheduled initial load with cleanup; retested.
- Browser review found timeline assessments appearing before synthetic compromise: moved fixed synthetic clock earlier; retested.
- Browser review found popup/blob report controls unreliable: replaced with an authenticated in-app report page; retested on a fresh tab.

Coverage instrumentation attempt: all 32 then-existing tests completed, but coverage.py could not create its SQLite data file under managed filesystem rules and raised an internal tool error. Coverage percentage is therefore **UNVERIFIED**; it is not reported as test failure or success.

## Migration

Command: `alembic upgrade head` followed by `alembic current` against `runtime-validation.db`.

Actual: upgrade completed; current revision `f0ec5a393b3b (head)`.

## Golden CLI

Command: `python -m app.cli golden` against a file-backed SQLite database.

Actual:

- Clean: `VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE`, 0, HIGH, VERIFIED.
- Partial: `CLOSURE_FAILED`, 1, OAuth grant, HIGH, VERIFIED.
- Full: `VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE`, 0, HIGH, VERIFIED.

Additional CLI runs:

- `missing-evidence`: `CLOSURE_UNVERIFIED`, LOW, DEGRADED.
- `partial-coverage`: `PARTIALLY_VERIFIED`, LOW, DEGRADED.
- `large-demo`: 596 identities, 1,001 events, seed 0.5202s, assessment 0.1949s, expected failed result.

## Live HTTP and persistence

Uvicorn was started on `127.0.0.1:8000`. Actual responses: health 200/healthy; dashboard 200; incident 200; report HTML 200; invalid token 401. The server was stopped and restarted against the same SQLite file; incident ID, verified status, and three-assessment history persisted.

## Frontend

- `pnpm peers check`: no peer dependency issues.
- `pnpm typecheck`: exit 0.
- `pnpm lint`: exit 0.
- Vite production build: exit 0; 1,796 modules; CSS 25.90 kB (5.93 kB gzip); JS 233.50 kB (71.60 kB gzip); 15.45s.
- `pnpm audit --prod`: no known vulnerabilities found.

Browser interaction verified dashboard, incident detail, golden failed state, OAuth evidence lineage, graph, coverage map, commercial guardrail, final remediation/re-verification, and closure report. The final reviewed session had no console errors/warnings. At a 672 CSS-pixel viewport, `scrollWidth` equalled `innerWidth`, so no horizontal document overflow was present. Nine actual product screenshots are retained under `competition/HADATHA_2026/assets/`.

## Security/dependency checks

- `pip check`: no broken requirements after upgrading FastAPI, Starlette, python-multipart, and pytest to the pinned versions in `requirements.txt`.
- `pip-audit 2.10.1 --path .venv/Lib/site-packages`: no known vulnerabilities found in the final installed environment.
- Claim scan: no unsafe absolute claim phrases.
- Private key/AWS access-key shape scan: none.
- TODO/FIXME/HACK scan: none.

## Competition closure-oracle sensitivity

The added sensitivity test intentionally applies the verified-closure expectation to the partial-remediation state. That incorrect expectation raises an assertion failure, proving the test oracle rejects a false positive. The same expectation passes only after final OAuth removal and a new authoritative assessment.
