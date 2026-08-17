# Technical Validation

## Hypothesis

TrustProof can detect incident-attributable residual authority left by incomplete identity remediation and can distinguish that result from evidence-limited closure.

## Test

The authorized Mock Entra lab created a clean TrustProof Lab Bank environment and four identity changes from provider state + audit events: malicious authentication method, OAuth grant, service-principal credential, and privileged group membership. Partial remediation removed three while `AUTH-OAUTH-001` continued to be active even though its remediation status said `REPORTED_SUCCESS`. TrustProof re-queried provider state and rebuilt the incident authority path.

Full remediation then removed the OAuth grant from authoritative state. Separate runs removed critical historical audit visibility and added a critical, unsupported Legacy IAM domain.

## Actual results — 2026-08-17

| Stage | Actual decision | Residual | Confidence | Integrity |
|---|---|---:|---|---|
| Clean state | VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE | 0 | HIGH | VERIFIED |
| Partial remediation | CLOSURE_FAILED | 1 OAuth grant | HIGH | VERIFIED |
| Full remediation | VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE | 0 | HIGH | VERIFIED |
| Missing critical history | CLOSURE_UNVERIFIED | 0 known | LOW | DEGRADED |
| Critical Legacy IAM unobserved | PARTIALLY_VERIFIED | 0 known | LOW | DEGRADED |

All 33 automated tests passed. The standalone golden CLI, Alembic migration, live HTTP server, and browser UI were also executed.

## Lab metrics

- Residual-authority type detection: 5/5 supported isolated scenarios (MFA, OAuth, service-principal credential, privileged group membership, mailbox delegation).
- Synthetic false negatives: 0 across those five isolated positive cases and the golden case.
- Synthetic false positives: 0 in the approved-change negative-control test.
- Evidence completeness in the golden OAuth finding: 2/2 required evidence classes (historical audit and authoritative current state), each with distinct event/collection time and SHA-256 marker.
- Supported golden coverage: 7/7 declared dimensions observed with a dataset-backed 30/30-day window.
- Large lab dataset: 596 identity objects and 1,001 change events. Seed: 0.5202 seconds; assessment: 0.1949 seconds.
- Live API, 20 local requests per endpoint: dashboard mean 20.71 ms (max 299.88 ms including cold outlier); incident detail mean 7.33 ms; authority graph mean 4.50 ms; report JSON mean 8.04 ms.

These are local synthetic measurements on the Codex Windows runtime, not enterprise-scale or production-performance claims.

## Interpretation

The MVP proves the narrow technical hypothesis within Mock Entra scope. It does not validate Microsoft Graph behavior, cross-platform correlation, production scale, or commercial demand.

