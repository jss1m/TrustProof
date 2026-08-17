# Test Matrix

Statuses reflect actual execution on 2026-08-17.

| ID | Requirement | Test | Expected | Actual | Status | Evidence |
|---|---|---|---|---|---|---|
| TP-001 | Application startup | Start Uvicorn | Startup complete | Startup complete | PASS | live Uvicorn run |
| TP-002 | Health API | GET `/api/v1/health` | healthy | healthy, 200 | PASS | live HTTP + API test |
| TP-003 | Migration | Alembic upgrade/current | head | `f0ec5a393b3b (head)` | PASS | live migration run |
| TP-004 | Clean lab | Seed + assess | no failure | verified, residual 0 | PASS | golden CLI/test |
| TP-005 | OAuth residual | Partial remediation | failed | failed, OAuth=1 | PASS | golden CLI/test |
| TP-006 | Full remediation | Remove OAuth + re-query | verified scoped | verified, residual 0 | PASS | golden CLI/test |
| TP-007 | Remediation success trap | claim success, state active | failed | failed | PASS | `test_remediation_success_trap_current_state_wins` |
| TP-008 | MFA persistence | isolated type test | fail then resolve | fail then resolve | PASS | parametrized authority test |
| TP-009 | SP credential | isolated type test | fail then resolve | fail then resolve | PASS | parametrized authority test |
| TP-010 | Privileged group | isolated type test | fail then resolve | fail then resolve | PASS | parametrized authority test |
| TP-011 | Mailbox delegation | isolated type test | fail then resolve | fail then resolve | PASS | parametrized authority test |
| TP-012 | Derived path | A→Group→Role→Resource | preserved | exact path rendered | PASS | derived path test + browser graph |
| TP-013 | Baseline poisoning | malicious T1 before confirmed T2 | not legitimate | incident-related | PASS | baseline test |
| TP-014 | Horizon boundaries | before/start/end/after | deterministic classes | matched | PASS | boundary test |
| TP-015 | Approved change | valid ITSM evidence | legitimate/no finding | legitimate/no finding | PASS | false-positive test |
| TP-016 | Missing ITSM | no ticket | suspicious, not invented malicious | suspicious | PASS | baseline test |
| TP-017 | Confidence rules | complete/partial/indirect | high/medium/low | high/medium/low | FIXED & RETESTED | confidence test; 31/1 then 33/0 run |
| TP-018 | Hash mismatch | tampered evidence | degraded/unverified | degraded/unverified | PASS | integrity test |
| TP-019 | Missing audit | critical history absent | unverified | unverified | PASS | CLI + automated test |
| TP-020 | Unsupported domain | Legacy IAM no adapter | not observed | not observed | PASS | partial coverage test |
| TP-021 | Blind-spot propagation | critical not observed | partial | partial | PASS | CLI + automated test |
| TP-022 | Stale telemetry | state older than four hours | low/unverified | low/unverified | PASS | stale telemetry test |
| TP-023 | Conflicting evidence | removal claim vs active state | not safe | failed | PASS | conflict test |
| TP-024 | Timestamp separation | event/collection/assessment | distinct fields | distinct | PASS | golden evidence assertions |
| TP-025 | Deduplication | simulate twice | 4 events, 4 objects | 4 and 4 | PASS | idempotency test |
| TP-026 | Repeated assessment | no state change | stable/no duplicate per assessment | stable | PASS | repeated verification test |
| TP-027 | Assessment history | failed then verified | preserve both | preserved | PASS | golden history test + restart API |
| TP-028 | Referential integrity | delete incident | no unintended orphans | zero dependent rows | PASS | cascade test |
| TP-029 | RBAC | auditor/analyst/commander/admin | 401/403/allowed | matched | PASS | API RBAC tests |
| TP-030 | Input validation | malformed JSON/enums/long text/dates | 4xx safe | 404/422 | PASS | API validation tests |
| TP-031 | SQL injection input | injection-like path | no query bypass | 404 | PASS | API security test |
| TP-032 | Report XSS escaping | script-like incident name | escaped | escaped | PASS | report escaping test |
| TP-033 | Report consistency | residual 1 then 0/resolved | match DB | matched | PASS | API report test + browser |
| TP-034 | Commercial guardrail | 20 synthetic + 3 real | real count 3, threshold not met | matched | PASS | commercial API test |
| TP-035 | Empty state | empty database dashboard | no incident/crash | no incident | PASS | API + UI empty-state implementation |
| TP-036 | Refresh persistence | server restart | incident/history persists | persisted, history=3 | PASS | two live Uvicorn runs |
| TP-037 | Large dataset | 596 identities/1001 events | no crash | 0.1949s assessment | PASS | performance lab/test |
| TP-038 | Frontend typecheck | TypeScript | zero errors | zero errors | PASS | `pnpm typecheck` |
| TP-039 | Frontend lint | ESLint | zero errors | zero errors | FIXED & RETESTED | React effect rule fixed |
| TP-040 | Frontend build | Vite production | build | 1,796 modules, 233.50 kB JS | PASS | final Vite build |
| TP-041 | Frontend/backend | browser loads API data | real DB state shown | matched failed and verified states | PASS | in-app Browser run |
| TP-042 | Responsive layout | constrained breakpoint | no horizontal overflow | scrollWidth=innerWidth | PASS | browser viewport test |
| TP-043 | Browser console | fresh final tab | no errors/warnings | none | PASS | browser log inspection |
| TP-044 | Unsafe claims | repository scan | none | none | PASS | `rg` claim scan |
| TP-045 | Secret shapes | private/AWS key scan | none | none | PASS | `rg` secret scan |
| TP-046 | Docker Compose | build and run | services start | Docker unavailable | UNVERIFIED | Docker command not installed |
| TP-047 | Real Microsoft Graph | read-only adapter | tenant query | skeleton only | NOT IMPLEMENTED | known limitation |
| TP-048 | Python CVE scan | pip-audit installed environment | no known vulnerabilities | none found after dependency upgrades | PASS | final `pip-audit --path .venv/Lib/site-packages` run |
| TP-049 | Closure-oracle sensitivity | force an incorrect verified expectation on active OAuth state | assertion must fail | incorrect expectation rejected; final remediated state accepted | PASS | `test_closure_oracle_rejects_false_closure_then_accepts_verified_state` |
| TP-050 | Guided Hadatha demo | execute six stages through running UI | failed then verified; history retained | matched API-backed state and persisted history | PASS | in-app Browser run + screenshots 04/09 |
| TP-051 | Major-screen review | navigate all seven product screens | meaningful state, no console errors | all screens populated; zero warnings/errors | PASS | in-app Browser review |
| TP-052 | Narrow competition layout | 672 CSS-pixel viewport | no horizontal document overflow | `scrollWidth = innerWidth = 672` | PASS | in-app Browser viewport inspection |
