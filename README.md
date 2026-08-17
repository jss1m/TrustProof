# TrustProof

## Independent Identity Closure Assurance

TrustProof is a defensive cybersecurity research prototype. It demonstrates a narrow, incident-scoped method for verifying whether incident-attributable residual identity authority remains after remediation, while making the evidence boundary and blind spots explicit.

> **Verify whether incident-attributable residual identity authority remains after remediation.**

It is not production ready and does not claim complete attacker removal, complete visibility, commercial validation, or a live enterprise identity integration.

## Why TrustProof?

```text
Identity Compromise
        ↓
Containment
        ↓
Remediation reports “Success”
        ↓
But did attacker-created authority survive?
        ↓
TrustProof independent verification
```

Detection identifies compromise. Response contains and remediates it. TrustProof independently evaluates whether the evidence supports closing the identity incident within the observed scope.

## What TrustProof Is

TrustProof is an incident-scoped defensive cybersecurity prototype designed to verify whether incident-attributable residual identity authority remains after remediation.

It keeps the identity provider's current authority state separate from remediation workflow status. A remediation tool can report success while an OAuth grant remains active; TrustProof treats the authoritative re-read as the deciding evidence within the supported scope.

## Problem

Identity response commonly moves through detection, containment, and remediation. A separate closure question remains: did the response actually remove the authority created or changed during the compromise horizon, and can that conclusion be traced to current and historical evidence?

```text
Detection → Containment → Remediation → Independent Closure Verification
```

## Core Question

> After the SOC, ITDR, and IAM tools report that an identity incident has been remediated, what independent evidence shows that the attacker-created authority no longer provides a usable access path — and what are the limits of that evidence?

## Core Workflow

```text
Identity Incident
      ↓
Compromise Horizon
      ↓
Trusted Baseline Reconstruction
      ↓
Identity Delta
      ↓
Residual Authority Analysis
      ↓
Remediation
      ↓
Authoritative Re-verification
      ↓
Closure Assurance Decision
```

## Closure States

- `VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE`: no incident-attributable residual authority was found, and the required evidence and critical coverage checks passed. This conclusion is limited to the observed scope.
- `CLOSURE_FAILED`: active incident-attributable residual authority remains.
- `CLOSURE_UNVERIFIED`: missing, stale, conflicting, or integrity-degraded evidence prevents a defensible closure conclusion.
- `PARTIALLY_VERIFIED`: observed domains passed, but a critical domain or authority class remains outside current-state visibility.

## Key Capabilities

- Incident-scoped investigation and compromise-horizon modeling
- Deterministic trusted-baseline reconstruction
- Detection of supported residual authority types
- Authority-path graph construction
- Evidence lineage with event, collection, and assessment timestamps
- Rule-based evidence confidence and SHA-256 integrity checks
- Coverage maps and explicit blind-spot propagation
- Authoritative state re-verification through a provider adapter
- Append-only closure-assessment history in normal workflows
- Synthetic defensive identity incident lab and commercial-validation guardrails

## Supported MVP Scope

| Category | Current state |
|---|---|
| Implemented | FastAPI API, SQLite persistence, Alembic migration, RBAC scaffold, Mock Entra adapter, baseline and closure engines, evidence records, coverage map, React dashboard, CLI lab, automated backend tests |
| Mocked | Identity provider state, audit events, identities, incidents, remediation actions, and demo bearer-token authentication |
| Planned | Read-only production identity connectors, enterprise OIDC, tenant isolation, signed/anchored evidence, production database and operational controls |
| Unsupported | Live Microsoft Graph/Entra, AWS IAM, Okta, Google Workspace, GitHub, Salesforce, Legacy IAM, production remediation, and cross-platform arbitrary attack-path discovery |

The current MVP uses a local Mock Entra identity provider for reproducible defensive testing. No production Microsoft Graph integration is implemented or claimed.

## Golden Scenario

```text
1. Create a synthetic identity compromise
2. Introduce multiple malicious authority changes
3. Perform partial remediation
4. Leave an OAuth grant active while remediation reports success
5. TrustProof detects Residual Authority
6. Closure = Failed
7. Remove the OAuth grant
8. Re-run authoritative verification
9. Closure = Verified Closed Within Observed Scope
```

## Hadatha 2026 Submission

Prepared for submission to the Hadatha Cybersecurity Industry Excellence Initiative 2026. This statement does not imply selection, endorsement, certification, or award status.

- [Hadatha 2026 submission material](competition/HADATHA_2026/)
- Guided competition route after local startup: `http://localhost:5173/demo`

## Prototype Demonstration

The screenshots below were captured from the running local prototype against the clearly labelled synthetic TrustProof Lab Bank scenario. They are not design mockups and do not contain production tenant data.

### Remediation reports success, but closure fails

![TrustProof detects a residual OAuth grant after remediation reports success](competition/HADATHA_2026/assets/04-closure-failed.png)

### The exact residual authority path

![Residual OAuth authority path and authoritative re-check](competition/HADATHA_2026/assets/05-residual-authority.png)

### Evidence lineage behind the decision

![Historical audit and authoritative current-state evidence](competition/HADATHA_2026/assets/06-evidence-lineage.png)

### Coverage and limits are explicit

![Dimension-based coverage and stated V1 limits](competition/HADATHA_2026/assets/08-coverage-map.png)

### Re-verification proves qualified closure

![Verified closed within observed scope after the OAuth grant is removed](competition/HADATHA_2026/assets/09-verified-closure.png)

## Architecture

```text
React + TypeScript + Vite
          │ authenticated REST
FastAPI + server-side RBAC
          ├── baseline reconstruction
          ├── residual-authority analysis and graph
          ├── evidence confidence and integrity
          ├── closure-decision invariants
          └── IdentityProviderAdapter
                    └── MockEntraAdapter
          │
SQLAlchemy + Alembic + SQLite
```

The major components are the frontend dashboard, backend/API, database, identity-adapter contract, evidence engine, residual-authority engine, closure engine, and synthetic lab. See [Architecture](docs/ARCHITECTURE.md) and [Security Architecture](docs/SECURITY_ARCHITECTURE.md).

## Technology Stack

- Python 3.12, FastAPI, Pydantic, SQLAlchemy, Alembic, pytest
- React 19, TypeScript 5, Vite 8, ESLint, pnpm
- SQLite for the local MVP
- Dockerfiles and Docker Compose for local packaging; Compose execution remains unverified

## Repository Layout

```text
backend/       API, domain models, engines, adapter, migration, and tests
frontend/      React dashboard and production build configuration
lab/           authorized synthetic scenario documentation
docs/          architecture, validation evidence, test matrix, and limitations
validation/    interview, pilot, and willingness-to-pay validation pack
scripts/       Windows launch and golden-scenario helpers
```

## Local Installation

Prerequisites used for the published validation: Python 3.12, Node.js 24, pnpm 11, and PowerShell. Equivalent current runtimes may work but were not part of the recorded validation.

```powershell
git clone <repository-url>
cd TrustProof
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd frontend
pnpm install --frozen-lockfile
cd ..
Copy-Item .env.example .env
```

The root `.env` is ignored by Git. The example values are synthetic local placeholders only.

Initialize or upgrade the local schema from `backend/`:

```powershell
cd backend
..\.venv\Scripts\alembic.exe upgrade head
cd ..
```

## Running the Backend

```powershell
.\scripts\run-backend.ps1
```

The API listens on `http://127.0.0.1:8000`; health is available at `GET /api/v1/health`.

## Running the Frontend

In a second terminal:

```powershell
.\scripts\run-frontend.ps1
```

Open `http://localhost:5173`. The frontend's fallback bearer value matches the synthetic local commander token in `.env.example`; it is not a production credential or authentication design.

## Running the Demo

```powershell
.\scripts\golden-scenario.ps1
```

The partial-remediation assessment must return `CLOSURE_FAILED` with one OAuth finding. After final remediation, the new assessment must return `VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE` with zero current findings.

Additional supported CLI scenarios can be run from `backend/`:

```powershell
..\.venv\Scripts\python.exe -m app.cli missing-evidence
..\.venv\Scripts\python.exe -m app.cli partial-coverage
```

## Running Tests

```powershell
cd backend
..\.venv\Scripts\python.exe -m pip check
..\.venv\Scripts\python.exe -m pytest -p no:cov --tb=short

cd ..\frontend
pnpm peers check
pnpm typecheck
pnpm lint
pnpm build
pnpm audit --prod
```

There is no standalone frontend unit-test suite in the current MVP. TypeScript, ESLint, production-build, dependency, API, browser, and backend automated checks are recorded in [Validation Evidence](docs/VALIDATION_EVIDENCE.md) and [Test Matrix](docs/TEST_MATRIX.md).

## Validation Status

Technical validation results are based on the included synthetic defensive lab. The automated and CLI evidence demonstrates the supported Mock Entra scenario only; it does not validate production identity-provider behavior or enterprise scale.

Commercial validation must be based on real interviews and pilot evidence; synthetic validation records must not be treated as customer validation. The repository contains no real interview records, and commercial status is **NOT VALIDATED**. See [Commercial Validation Plan](validation/COMMERCIAL_VALIDATION_PLAN.md).

## Demo Data Safety

All identities, incidents, evidence, organizations, and security events included in the demo environment are synthetic and intended solely for defensive testing and demonstration.

## Security Notice

TrustProof is a defensive cybersecurity research and prototyping project. The included security simulations operate only on synthetic/local identity data and are not intended for unauthorized access or exploitation.

Review [Security Policy](SECURITY.md) before reporting a vulnerability. Do not place credentials, real incident data, customer data, or sensitive exploit details in a public issue.

## Limitations

See [Known Limitations](docs/KNOWN_LIMITATIONS.md). In particular, live identity connectors, production authentication, multi-tenant isolation, production-scale validation, and commercial evidence are not implemented.

## Contributing

See [Contributing](CONTRIBUTING.md). Contributions must remain defensive and use synthetic data only.

## License

Licensed under the [Apache License 2.0](LICENSE).
