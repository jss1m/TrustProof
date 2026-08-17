import pytest
from sqlalchemy import func, select
from app.models import AuthorityObject, ClosureAssessment, Evidence, IdentityChange, ResidualAuthority
from app.services.lab import LAB_INCIDENT_ID, final_remediation, partial_remediation, seed_clean, simulate_compromise
from app.services.verification import run_assessment


def test_end_to_end_golden_scenario(db):
    seed_clean(db)
    clean = run_assessment(db, LAB_INCIDENT_ID)
    assert clean.status == "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE"
    assert clean.residual_authority_count == 0

    simulate_compromise(db)
    assert db.scalar(select(func.count()).select_from(IdentityChange)) == 4
    assert db.scalar(select(func.count()).select_from(AuthorityObject).where(AuthorityObject.active)) == 4

    partial_remediation(db)
    failed = run_assessment(db, LAB_INCIDENT_ID)
    assert failed.status == "CLOSURE_FAILED"
    assert failed.residual_authority_count == 1
    finding = failed.findings[0]
    assert finding.authority_type == "OAUTH_GRANT"
    assert finding.remediation_status == "REPORTED_SUCCESS"
    assert finding.current_state == "ACTIVE"
    assert finding.origin_identity == "alice@trustproof.lab"
    assert finding.actor == "alice@trustproof.lab"
    assert finding.target_resource == "Executive-Mailbox"
    assert finding.authority_path == ["alice@trustproof.lab", "Finance-OAuth-App", "Mail.ReadWrite", "Executive-Mailbox"]
    assert finding.explanation
    assert len(finding.evidence) == 2
    assert {e.source_type for e in finding.evidence} == {"HISTORICAL_AUDIT", "CURRENT_STATE"}
    assert all(e.event_time != e.collected_at for e in finding.evidence)
    assert all(len(e.content_hash) == 64 for e in finding.evidence)

    final_remediation(db)
    closed = run_assessment(db, LAB_INCIDENT_ID)
    assert closed.status == "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE"
    assert closed.residual_authority_count == 0
    history = list(db.scalars(select(ClosureAssessment).order_by(ClosureAssessment.assessed_at)).all())
    assert [a.status for a in history][-2:] == ["CLOSURE_FAILED", "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE"]
    assert db.get(ClosureAssessment, failed.assessment_id).status == "CLOSURE_FAILED"


def test_remediation_success_trap_current_state_wins(db):
    seed_clean(db); simulate_compromise(db); partial_remediation(db)
    oauth = db.get(AuthorityObject, "AUTH-OAUTH-001")
    assert oauth.reported_remediation_status == "REPORTED_SUCCESS" and oauth.active is True
    result = run_assessment(db, LAB_INCIDENT_ID)
    assert result.status == "CLOSURE_FAILED"


def test_duplicate_simulation_is_idempotent(db):
    seed_clean(db); simulate_compromise(db); simulate_compromise(db)
    assert db.scalar(select(func.count()).select_from(IdentityChange)) == 4
    assert db.scalar(select(func.count()).select_from(AuthorityObject)) == 4


def test_repeated_verification_stable_without_duplicate_findings(db):
    seed_clean(db); simulate_compromise(db); partial_remediation(db)
    first = run_assessment(db, LAB_INCIDENT_ID)
    second = run_assessment(db, LAB_INCIDENT_ID)
    assert first.status == second.status == "CLOSURE_FAILED"
    assert first.residual_authority_count == second.residual_authority_count == 1
    for assessment in [first, second]:
        assert db.scalar(select(func.count()).select_from(ResidualAuthority).where(ResidualAuthority.assessment_id == assessment.assessment_id)) == 1
        assert db.scalar(select(func.count()).select_from(Evidence).join(ResidualAuthority).where(ResidualAuthority.assessment_id == assessment.assessment_id)) == 2


def test_closure_oracle_rejects_false_closure_then_accepts_verified_state(db):
    """Sensitivity check: the critical oracle must fail on the deliberately incorrect state."""
    seed_clean(db); simulate_compromise(db); partial_remediation(db)
    failed = run_assessment(db, LAB_INCIDENT_ID)
    with pytest.raises(AssertionError, match="false closure"):
        assert failed.status == "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE", "false closure"

    final_remediation(db)
    closed = run_assessment(db, LAB_INCIDENT_ID)
    assert closed.status == "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE"
    assert closed.residual_authority_count == 0
