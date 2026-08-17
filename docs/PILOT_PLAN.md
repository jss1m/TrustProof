# TrustProof Pilot Plan

## Scope

A short, read-only pilot in a test environment using either an authorized identity-incident simulation or a sanitized historical incident. TrustProof verifies; it does not remediate production state.

## Participants

DFIR Lead, SOC/IR Manager, Identity Security Lead, one IAM administrator, and a named security owner. Auditor participation is optional but useful for report evaluation.

## Method

1. Document the current manual closure workflow, consoles, teams, and evidence artifacts.
2. Agree the incident scope, compromise horizon, critical domains, log windows, and blind-spot policy.
3. Run the existing workflow and record actual times.
4. Run TrustProof against the same authorized scope with read-only permissions.
5. Independently adjudicate each finding and missed authority path.
6. Compare evidence collection and closure decision quality without inferring production ROI.

## KPIs

- Analyst time spent on closure verification
- Residual authority detected and adjudicated
- Systems manually checked
- Evidence collection time
- Time-to-closure
- False positive and false negative rates against agreed ground truth
- Coverage completeness by dimension
- Analyst confidence before and after (same question and scale)

## Exit criteria

The pilot is technically useful only if ground truth can be established, blind spots are explicit, no critical false closure occurs, and analysts can trace every conclusion. Commercial commitment and willingness to pay are measured separately; no ROI claim is made before real data exists.

