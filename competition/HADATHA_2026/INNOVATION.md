# TrustProof Innovation

## The differentiated problem boundary

Security products commonly emphasize detection, attack-path discovery, containment, remediation, and recovery orchestration. TrustProof focuses on a narrower decision boundary: **incident-scoped post-remediation identity closure assurance**.

It does not ask only whether remediation actions were executed. It asks whether incident-attributable authority still exists in current authoritative state, whether the evidence supports attribution and absence, and which relevant domains remain outside observation.

## Technical wedge

- **Compromise Horizon:** bounds the investigation without treating detection time as the first attacker activity.
- **Trusted Baseline Reconstruction:** classifies historical changes using incident actors, approvals, ITSM references, event timing, and current state; age alone does not establish trust.
- **Residual Authority:** represents usable authority created or modified during the incident rather than only the compromised account.
- **Independent re-verification:** re-reads provider state instead of accepting a workflow's remediation-success flag.
- **Evidence Lineage:** connects the closure conclusion to historical audit evidence, authoritative current state, timestamps, provenance, confidence rationale, and integrity markers.
- **Coverage and blind spots:** qualifies the decision by critical dimensions instead of displaying an arbitrary completeness percentage.
- **Four-state closure semantics:** distinguishes failed, unverified, partially verified, and verified-within-observed-scope outcomes.

## Current implementation boundary

These mechanisms are implemented and tested against a local synthetic Mock Entra adapter. Live provider integrations and cross-vendor correlation are planned work, not current capabilities. TrustProof does not claim that no other product addresses adjacent problems; its defensible differentiation is the combination of the incident-scoped closure decision, evidence lineage, and explicit evidence boundary.

