# Technical Evidence — Hadatha 2026 Preparation

Validation date: 2026-08-17. Environment: Windows, Python 3.12, Node.js 24, pnpm 11, SQLite, Mock Entra synthetic provider.

## Mandatory validation

| ID | Control | Actual evidence | Status |
|---|---|---|---|
| TV-01 | OAuth remains after partial remediation | assessment returned `CLOSURE_FAILED` with one residual path | PASS |
| TV-02 | Remaining authority identified | finding type `OAUTH_GRANT`; target `Executive-Mailbox` | PASS |
| TV-03 | Evidence Lineage exists | historical audit + authoritative current state with separate timestamps and SHA-256 markers | PASS |
| TV-04 | OAuth authority removed | Mock Entra authoritative object changed to inactive | PASS |
| TV-05 | New assessment after removal | `VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE`, residual 0 | PASS |
| TV-06 | Critical evidence missing | `CLOSURE_UNVERIFIED`, LOW confidence, DEGRADED integrity | PASS |
| TV-07 | Critical domain not observed | `PARTIALLY_VERIFIED` | PASS |
| TV-08 | Remediation success trap | `REPORTED_SUCCESS` + active state produced `CLOSURE_FAILED` | PASS |
| TV-09 | Potentially poisoned baseline | pre-incident change was not blindly classified as trusted | PASS |
| TV-10 | Historical assessment retained | failed assessment remained after later verified assessment | PASS |

## Test-the-tests sensitivity control

`test_closure_oracle_rejects_false_closure_then_accepts_verified_state` deliberately applies the verified-closure expectation to the partial-remediation state. The incorrect expectation raises an assertion failure. After final remediation, the verified expectation and zero-residual assertion pass.

## Executed commands and current outputs

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -p no:cov --tb=short
```

Actual: `34 passed in 5.57s` on the final competition-preparation run.

```powershell
cd frontend
pnpm typecheck
pnpm lint
pnpm build
```

Actual: TypeScript PASS; ESLint PASS; Vite production build PASS; 1,796 modules; 233.50 kB JavaScript, 71.60 kB gzip.

## Browser and visual evidence

- Executed the complete six-stage competition route against the running backend: partial remediation produced `CLOSURE_FAILED`; final remediation followed by a new authoritative assessment produced `VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE`.
- Confirmed that the earlier failed assessment remains in persisted assessment history after the later verified assessment.
- Reviewed all seven major navigation screens; the browser console contained no warnings or errors.
- Checked a 672 CSS-pixel narrow viewport; document `scrollWidth` equalled `innerWidth`, so no horizontal document overflow was present.
- Saved nine actual prototype screenshots under [`assets/`](assets/README.md).

## Evidence limitations

The results prove behavior only within the deterministic synthetic lab. They do not validate live Microsoft Graph behavior, production identity data, tenant isolation, enterprise scale, or commercial demand.
