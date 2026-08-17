# Contributing to TrustProof

TrustProof welcomes focused contributions that improve the defensive, evidence-backed identity-closure prototype.

## Setup

Follow the [local installation instructions](README.md#local-installation). Create a feature branch from `main`; keep each change narrow and describe its supported scope and limitations clearly.

## Before opening a pull request

Run the applicable checks:

```powershell
cd backend
..\.venv\Scripts\python.exe -m pip check
..\.venv\Scripts\python.exe -m pytest -p no:cov --tb=short

cd ..\frontend
pnpm peers check
pnpm typecheck
pnpm lint
pnpm build
```

Pull requests should include tests for changed behavior, preserve closure-decision invariants, keep evidence boundaries explicit, and update documentation when supported scope changes. Avoid unrelated formatting or dependency churn.

## Safety and data rules

- Never commit credentials, tokens, private keys, tenant configuration, or local `.env` files.
- Never commit real identities, incidents, customer information, corporate logs, or confidential documents.
- Use synthetic domains and fictional organizations such as `trustproof.lab` and `TrustProof Lab Bank`.
- Keep simulations defensive and authorized. Do not add credential harvesting, exploitation, persistence deployment, or destructive tenant actions.
- Do not claim production readiness, customer adoption, complete detection, attacker eradication, or commercial validation without verifiable evidence.

By contributing, you agree that your contribution is provided under the repository's [Apache License 2.0](LICENSE).

