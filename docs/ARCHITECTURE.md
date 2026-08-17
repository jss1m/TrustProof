# Architecture

## Decision boundary

Closure decisions are limited to exactly four assessment outcomes:

- `VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE`
- `CLOSURE_FAILED`
- `CLOSURE_UNVERIFIED`
- `PARTIALLY_VERIFIED`

The invariant order is intentional: active incident-attributable authority fails closure; otherwise critical current-state blind spots produce partial verification; missing critical historical evidence, integrity degradation, or stale state produce unverified closure; only then can observed-scope closure be verified.

## Compromise horizon

`investigation_lookback_start ≤ event ≤ investigation_end` defines the investigated window. `confirmed_compromise_time` is the earliest proven malicious activity, not an automatic trust boundary. A pre-compromise event inside lookback remains suspicious or incident-related. The trusted baseline boundary is displayed only when backed by evidence; the engine never treats an old snapshot as trusted solely because it is old.

## Baseline reconstruction rules

1. A valid ITSM reference plus matching approval evidence produces `KNOWN_LEGITIMATE`.
2. A provider event linked to the incident actor inside the horizon produces `INCIDENT_RELATED`.
3. An in-horizon change without approval is `SUSPICIOUS`, not automatically malicious.
4. A pre-lookback change is `INSUFFICIENT_EVIDENCE`, never implicitly trusted.
5. Other events are `UNKNOWN`.

## Independent provider state

`IdentityChange` records what happened. `AuthorityObject` represents what the provider currently says exists. `reported_remediation_status` is metadata only. `MockEntraAdapter.list_authority()` re-queries current authority objects for every assessment. Findings are derived from state + event classification + policy; they are never inserted by the lab scenario.

## Evidence

Each finding receives an immutable historical audit evidence object and an authoritative current-state evidence object. `event_time`, `collected_at`, and `assessed_at` are separate. SHA-256 is recomputed from canonical evidence details. Integrity and confidence are independent rule-based outputs with human-readable reasons.

## Persistence and history

SQLite is used through SQLAlchemy with foreign keys enabled. PostgreSQL can replace the URL without changing domain services. Each assessment is appended; findings and evidence belong to that assessment. Cascade deletes are explicit for incident teardown in the lab.

