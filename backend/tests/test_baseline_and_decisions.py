from datetime import timedelta
from sqlalchemy import select
from app.models import Coverage, Evidence, IdentityChange
from app.services.baseline import classify_change
from app.services.lab import BASE_TIME, LAB_INCIDENT_ID, add_authority_scenario, seed_clean
from app.services.verification import run_assessment, stable_hash


def make_change(incident, when, approved=False, incident_actor=False):
    return IdentityChange(
        event_id=f"EVT-{when.timestamp()}-{approved}", incident_id=incident.incident_id,
        actor="alice@trustproof.lab", target="Object", change_type="ADD_OAUTH_GRANT",
        before_state={}, after_state={"approval_valid": approved, "incident_actor": incident_actor}, timestamp=when,
        source="Mock Entra Audit", source_event_id=f"SRC-{when.timestamp()}-{approved}",
        authorized_change_reference="CHG-1" if approved else None,
    )


def test_baseline_does_not_blindly_trust_preincident_snapshot(db):
    incident = seed_clean(db)
    change = make_change(incident, incident.confirmed_compromise_time - timedelta(hours=1), incident_actor=True)
    classification, _, _, inside = classify_change(incident, change)
    assert inside is True
    assert classification == "INCIDENT_RELATED"


def test_compromise_horizon_boundaries(db):
    incident = seed_clean(db)
    cases = [
        (incident.investigation_lookback_start - timedelta(microseconds=1), False, "INSUFFICIENT_EVIDENCE"),
        (incident.investigation_lookback_start, True, "SUSPICIOUS"),
        (incident.confirmed_compromise_time, True, "SUSPICIOUS"),
        (incident.investigation_end, True, "SUSPICIOUS"),
        (incident.investigation_end + timedelta(microseconds=1), False, "UNKNOWN"),
    ]
    for when, inside, expected in cases:
        result = classify_change(incident, make_change(incident, when))
        assert result[3] is inside
        assert result[0] == expected


def test_missing_itsm_is_suspicious_not_automatically_malicious(db):
    incident = seed_clean(db)
    change = make_change(incident, incident.confirmed_compromise_time)
    classification, reason, _, _ = classify_change(incident, change)
    assert classification == "SUSPICIOUS"
    assert "no approved change" in reason.lower()


def test_returns_unverified_when_evidence_missing(db):
    seed_clean(db)
    row = db.scalar(select(Coverage).where(Coverage.object_type == "Historical Audit"))
    row.historical_visibility = "NOT_OBSERVED"; row.completeness = "NOT_OBSERVED"; row.blind_spot_reason = "Audit collection disabled during horizon"
    db.commit()
    assert run_assessment(db, LAB_INCIDENT_ID).status == "CLOSURE_UNVERIFIED"


def test_returns_partially_verified_when_domain_not_observed(db):
    seed_clean(db)
    db.add(Coverage(incident_id=LAB_INCIDENT_ID, domain="Legacy IAM", object_type="All identity authority", current_state_visibility="NOT_OBSERVED", historical_visibility="NOT_OBSERVED", completeness="NOT_OBSERVED", blind_spot_reason="No V1 adapter", critical=True))
    db.commit()
    result = run_assessment(db, LAB_INCIDENT_ID)
    assert result.status == "PARTIALLY_VERIFIED"
    assert "Legacy IAM:All identity authority" in result.unverified_scope


def test_evidence_integrity_affects_closure(db):
    seed_clean(db)
    db.add(Evidence(incident_id=LAB_INCIDENT_ID, source="Mock Audit", source_type="HISTORICAL_AUDIT", authoritative=False, immutable=True, collected_at=BASE_TIME, event_time=BASE_TIME - timedelta(hours=1), raw_reference="tampered", content_hash="0" * 64, integrity_status="HASH_MISMATCH", confidence="LOW", details={}))
    db.commit()
    result = run_assessment(db, LAB_INCIDENT_ID)
    assert result.status == "CLOSURE_UNVERIFIED"
    assert result.evidence_integrity == "DEGRADED"


def test_stale_telemetry_lowers_confidence_and_prevents_strong_closure(db):
    seed_clean(db); authority = add_authority_scenario(db, "OAUTH_GRANT")
    authority.active = False; authority.current_state_collected_at = BASE_TIME - timedelta(hours=7); db.commit()
    result = run_assessment(db, LAB_INCIDENT_ID, now=BASE_TIME)
    assert result.evidence_confidence == "LOW"
    assert result.status == "CLOSURE_UNVERIFIED"


def test_active_authority_beats_conflicting_removal_claim(db):
    seed_clean(db); authority = add_authority_scenario(db, "OAUTH_GRANT")
    authority.reported_remediation_status = "REPORTED_SUCCESS"; authority.active = True; db.commit()
    assert run_assessment(db, LAB_INCIDENT_ID).status == "CLOSURE_FAILED"


def test_confidence_high_medium_low_rules(db):
    seed_clean(db)
    high = run_assessment(db, LAB_INCIDENT_ID)
    assert high.evidence_confidence == "HIGH" and high.confidence_why
    row = db.scalar(select(Coverage).where(Coverage.object_type == "Historical Audit"))
    row.historical_visibility = "PARTIAL"; row.completeness = "PARTIAL"; db.commit()
    medium = run_assessment(db, LAB_INCIDENT_ID)
    assert medium.evidence_confidence == "MEDIUM"
    row.current_state_visibility = "NOT_OBSERVED"; db.commit()
    low = run_assessment(db, LAB_INCIDENT_ID)
    assert low.evidence_confidence == "LOW"

