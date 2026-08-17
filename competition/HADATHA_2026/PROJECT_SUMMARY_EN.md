# TrustProof — Independent Identity Closure Assurance

TrustProof is an incident-scoped defensive cybersecurity prototype that verifies whether incident-attributable residual identity authority remains after remediation. It does not replace SIEM, XDR, IAM, PAM, ITDR, or SOAR platforms. It addresses the narrower post-remediation question: does the available evidence support closing the identity incident, and where does that evidence stop?

An attacker who compromises an identity can create additional authority—OAuth grants, authentication methods, service-principal credentials, privileged memberships, or mailbox delegation—that survives a password reset or session revocation. TrustProof reconstructs incident-related identity changes within the compromise horizon, re-reads authoritative provider state, analyzes residual authority paths, and qualifies the result using evidence confidence, integrity, and coverage.

The working MVP uses a local synthetic Mock Entra provider. Its golden scenario creates four malicious authority changes, removes three, and deliberately leaves an OAuth `Mail.ReadWrite` grant active while remediation reports success. TrustProof returns `CLOSURE_FAILED`. After the grant is removed and authoritative state is re-read, a new assessment returns `VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE`.

The prototype also demonstrates evidence lineage, authority paths, historical assessments, a compromise-horizon timeline, deterministic baseline reconstruction, dimension-based coverage, and explicit blind spots.

The current evidence is technical and synthetic. Live Microsoft Entra behavior, enterprise deployment, institutional impact, production scale, and commercial demand have not been validated.

