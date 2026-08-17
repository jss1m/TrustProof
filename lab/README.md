# TrustProof Technical Validation Lab

This lab is synthetic and authorized. It never connects to an external tenant, performs exploitation, harvests credentials, or scans a network.

All identities, incidents, evidence, organizations, and security events included in the demo environment are synthetic and intended solely for defensive testing and demonstration.

The provider state is stored independently from remediation workflow claims. The golden scenario creates four audit-backed identity changes, removes three, reports remediation success for all four, deliberately leaves the OAuth grant active, and asks the verification engine to re-query current state.

Run from `backend/` after setup:

```powershell
..\.venv\Scripts\python.exe -m app.cli golden
```

Individual stages are available as `seed`, `compromise`, `partial-remediation`, `verify`, `final-remediation`, and `verify` again.
