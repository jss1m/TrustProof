# TrustProof Impact

## Demonstrated Technical Impact

Within the synthetic lab, TrustProof:

- detected an active OAuth grant after remediation reported success;
- prevented a false closure and returned `CLOSURE_FAILED`;
- traced the result to historical and authoritative current-state evidence;
- preserved the failed assessment after a later verified assessment;
- returned `CLOSURE_UNVERIFIED` when critical history was absent;
- returned `PARTIALLY_VERIFIED` when a critical domain was outside observation;
- returned `VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE` after the residual grant was removed and state was re-read.

## Expected Institutional Impact — Not Yet Validated

If validated through authorized institutional pilots, TrustProof may:

- reduce the risk of closing incidents while attacker-created authority remains;
- reduce fragmented manual checks across identity consoles and logs;
- improve the traceability and quality of closure evidence;
- improve handover between SOC, DFIR, IAM, management, and audit stakeholders;
- expose incomplete remediation and visibility gaps earlier;
- support more consistent post-remediation closure criteria.

No financial savings, return on investment, customer adoption, or institutional outcome is claimed. These benefits remain hypotheses until measured with real teams and pilots.

