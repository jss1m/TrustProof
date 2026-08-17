# Known Limitations

- Microsoft Graph is not implemented. V1's only functioning provider is local Mock Entra.
- AWS IAM, Okta, Google Workspace, GitHub, Salesforce, and Legacy IAM have no adapters.
- Authentication uses clearly labelled local demo bearer tokens. Expiry, federation, MFA, key rotation, and enterprise OIDC are not implemented.
- The data model is not tenant-isolated for production. V1 is a single synthetic lab tenant.
- SQLite is appropriate only for this MVP. Concurrency, backup, high availability, and PostgreSQL migration have not been production-tested.
- Evidence hashes detect stored-content mismatch but are not externally signed, timestamped, or anchored in WORM storage.
- Authority paths are relational/JSON paths supplied by the adapter; V1 has no graph database and does not discover arbitrary cross-platform paths.
- Remediation controls alter Mock Entra only. TrustProof verification is primary; no production actuation is implemented.
- The historical window is a deterministic Mock dataset. Microsoft retention, throttling, pagination, eventual consistency, and permission edge cases are untested.
- The largest executed dataset was 596 identity objects and 1,001 events. This is not an enterprise-scale claim.
- The report has a print stylesheet and standalone HTML endpoint. Automated PDF rendering was not implemented.
- Docker Compose files are provided but were not executed because Docker is unavailable in the validation environment.
- The pre-publication Python dependency scan passed with `pip-audit 2.10.1`; this is a point-in-time result, not a guarantee against future disclosures.
- Coverage instrumentation could not persist its local coverage.py database under the managed filesystem; test coverage percentage is unverified.
- Real customer interviews, pilots, budget evidence, WTP, LOIs, ROI, and regulatory acceptance are absent. Commercial status is **NOT VALIDATED**.
