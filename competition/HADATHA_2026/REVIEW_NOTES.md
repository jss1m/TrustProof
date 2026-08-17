# Hadatha 2026 Review Notes

Date: 2026-08-17

## Competition-judge review

| Question a judge may ask | Evidence or change made |
|---|---|
| Can I understand the problem before knowing the architecture? | Added the guided `/demo` route, the false-closure statement, and a six-stage incident story. |
| Is the result hard-coded? | No. Every stage calls the lab or incident APIs and renders persisted assessment, finding, evidence, coverage, and provider-state records. |
| Can remediation success disagree with reality? | Yes. The failed-state screenshot shows `reported success` beside an authoritative `Still active` OAuth state. |
| Does the product overclaim zero risk? | No. The verdict is `Verified Closed Within Observed Scope`; unsupported external and legacy domains remain explicitly outside V1. |
| Is the demo using real organizational data? | No. The UI, documentation, and screenshots label the TrustProof Lab Bank dataset as synthetic and authorized. |
| Is commercial demand validated? | No. The current status remains `COMMERCIAL VALIDATION NOT YET ESTABLISHED`; synthetic records are excluded from real interview metrics. |

## DFIR / identity red-team review

| Failure mode challenged | Result |
|---|---|
| Trust a workflow status instead of provider state | Rejected; active authoritative state forces `CLOSURE_FAILED`. |
| Poison the baseline with a malicious pre-confirmation change | Rejected by the evidence-supported baseline boundary test. |
| Remove the finding from the latest view and erase the failure | Rejected; append-only assessment history retains the failed assessment after verified closure. |
| Close when evidence is missing, stale, conflicting, or hash-degraded | Rejected by closure invariants and automated negative-path tests. |
| Convert incomplete visibility into a coverage percentage | Rejected; coverage is dimension-based and critical gaps propagate `PARTIALLY_VERIFIED` or `CLOSURE_UNVERIFIED`. |
| Infer customer demand from a working technical demo | Rejected; only records labelled `REAL` contribute to validation thresholds. |

## Remaining honest limitations

- The identity provider is a deterministic Mock Entra adapter; Microsoft Graph and other production connectors are not implemented.
- Authentication and tenant isolation are scaffolds suitable for the local prototype, not production controls.
- Docker packaging exists but cannot be executed in the current environment because Docker is unavailable.
- No real DFIR/SOC/Identity interview evidence, pilot commitment, or willingness-to-pay record is present.
