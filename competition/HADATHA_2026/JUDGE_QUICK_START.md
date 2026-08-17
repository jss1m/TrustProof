# Judge Quick Start

The commands below were tested on Windows PowerShell with Python 3.12, Node.js 24, and pnpm 11.

## Install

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

## Initialize the database

```powershell
cd backend
..\.venv\Scripts\alembic.exe upgrade head
cd ..
```

## Start

Terminal 1:

```powershell
.\scripts\run-backend.ps1
```

Terminal 2:

```powershell
.\scripts\run-frontend.ps1
```

Open:

```text
http://localhost:5173/demo
```

The page is a guided synthetic defensive scenario. Each button calls the real TrustProof lab and assessment APIs; the UI does not manufacture results.

## CLI alternative

```powershell
.\scripts\golden-scenario.ps1
```

Expected sequence:

```text
CLEAN → VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE
PARTIAL_REMEDIATION → CLOSURE_FAILED (OAuth residual = 1)
FULL_REMEDIATION → VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE (residual = 0)
```

## Verify the project

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -p no:cov --tb=short
cd ..\frontend
pnpm typecheck
pnpm lint
pnpm build
```

The current MVP is local and synthetic. Do not connect it to a production tenant.

