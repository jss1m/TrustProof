# Security Architecture

```mermaid
flowchart TD
    A["Synthetic identity and audit sources"] --> B["IdentityProviderAdapter"]
    B --> C["MockEntraAdapter — implemented MVP"]
    C --> D["Evidence collection"]
    D --> E["Incident context"]
    E --> F["Compromise Horizon"]
    F --> G["Trusted Baseline Reconstruction"]
    G --> H["Residual Authority Engine"]
    H --> I["Authority Graph"]
    I --> J["Closure Verification Engine"]
    J --> K["Evidence Lineage + Coverage + Blind Spots"]
    K --> L["Closure Assessment"]
    P["Microsoft Entra / AWS IAM / Okta / SaaS — planned, not implemented"] -. future .-> B
```

The solid path is the implemented local MVP. The dashed path identifies future integrations only; it does not represent an active production connector.

- **Zero trust:** every protected API operation requires a bearer identity and role; remediation claims are treated as untrusted input.
- **Least privilege:** connector contract is read-only by default. V1 actions affect synthetic Mock Entra state only.
- **RBAC:** Analyst, Incident Commander, Auditor, and Administrator are enforced server-side. The UI role is not trusted.
- **Tenant isolation:** V1 is single-lab-tenant. Production requires tenant IDs on every row, tenant-scoped keys, authorization filters, and isolation tests.
- **Secrets:** configuration comes from environment variables. No production connector credentials are implemented or required by the local Mock Entra lab.
- **Evidence integrity:** evidence details are SHA-256 hashed; stored hashes are recomputed during assessment. Gaps and mismatches qualify closure.
- **Input safety:** bounded Pydantic fields, enums, and date validation; SQLAlchemy parameterization; no file-serving/path endpoints; React escapes displayed text; the HTML report explicitly escapes untrusted fields.
- **Auditability:** assessments are append-only in normal workflows and preserve decision/evidence history.
- **API safety:** debug is disabled, generic 500 responses prevent trace leakage, and CORS methods/origins are restricted.

The demo bearer tokens are authentication scaffolding, not production authentication. A pilot must use enterprise OIDC, key rotation, encrypted secrets, database tenant isolation, rate limiting, HTTPS, and centralized audit export.
