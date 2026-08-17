import pytest
from app.services.lab import LAB_INCIDENT_ID, add_authority_scenario, seed_clean
from app.services.verification import run_assessment


@pytest.mark.parametrize("authority_type", [
    "AUTHENTICATION_METHOD", "OAUTH_GRANT", "SERVICE_PRINCIPAL_CREDENTIAL",
    "PRIVILEGED_GROUP_MEMBERSHIP", "MAILBOX_DELEGATION",
])
def test_each_authority_type_fails_then_resolves(db, authority_type):
    seed_clean(db)
    authority = add_authority_scenario(db, authority_type)
    failed = run_assessment(db, LAB_INCIDENT_ID)
    assert failed.status == "CLOSURE_FAILED"
    assert failed.findings[0].authority_type == authority_type
    authority.active = False
    db.commit()
    closed = run_assessment(db, LAB_INCIDENT_ID)
    assert closed.status == "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE"


def test_detects_unremoved_oauth_grant(db):
    seed_clean(db); add_authority_scenario(db, "OAUTH_GRANT")
    assert run_assessment(db, LAB_INCIDENT_ID).findings[0].authority_type == "OAUTH_GRANT"


def test_detects_remaining_mfa_method(db):
    seed_clean(db); add_authority_scenario(db, "AUTHENTICATION_METHOD")
    assert run_assessment(db, LAB_INCIDENT_ID).residual_authority_count == 1


def test_detects_service_principal_credential(db):
    seed_clean(db); add_authority_scenario(db, "SERVICE_PRINCIPAL_CREDENTIAL")
    assert run_assessment(db, LAB_INCIDENT_ID).status == "CLOSURE_FAILED"


def test_detects_privileged_group_persistence(db):
    seed_clean(db); add_authority_scenario(db, "PRIVILEGED_GROUP_MEMBERSHIP")
    assert run_assessment(db, LAB_INCIDENT_ID).status == "CLOSURE_FAILED"


def test_derived_authority_path_is_preserved(db):
    seed_clean(db); add_authority_scenario(db, "DERIVED_ROLE_PATH", derived=True)
    finding = run_assessment(db, LAB_INCIDENT_ID).findings[0]
    assert finding.authority_path == ["alice@trustproof.lab", "Group B", "Role C", "Resource D"]


def test_approved_change_not_a_false_positive(db):
    seed_clean(db); add_authority_scenario(db, "OAUTH_GRANT", approved=True)
    result = run_assessment(db, LAB_INCIDENT_ID)
    assert result.status == "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE"
    assert result.residual_authority_count == 0

