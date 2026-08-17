import hashlib
import json
from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..adapters.mock_entra import MockEntraAdapter
from ..models import ClosureAssessment, Coverage, Evidence, IdentityChange, Incident, ResidualAuthority
from .baseline import reconstruct_baseline
from .timeutils import aware


SUPPORTED_AUTHORITY = {
    "AUTHENTICATION_METHOD": "HIGH",
    "OAUTH_GRANT": "CRITICAL",
    "SERVICE_PRINCIPAL_CREDENTIAL": "CRITICAL",
    "PRIVILEGED_GROUP_MEMBERSHIP": "CRITICAL",
    "MAILBOX_DELEGATION": "HIGH",
    "DERIVED_ROLE_PATH": "CRITICAL",
}


def stable_hash(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()


def evidence_integrity(db: Session, incident_id: str, coverage: list[Coverage]) -> tuple[str, list[str]]:
    reasons: list[str] = []
    existing = db.scalars(select(Evidence).where(Evidence.incident_id == incident_id)).all()
    if any(item.integrity_status == "HASH_MISMATCH" or item.content_hash != stable_hash(item.details) for item in existing):
        reasons.append("At least one collected evidence object has a hash mismatch.")
    incomplete_history = [c for c in coverage if c.critical and c.historical_visibility in {"PARTIAL", "NOT_OBSERVED"}]
    if incomplete_history:
        reasons.append("Critical historical coverage contains missing or unavailable intervals.")
    if reasons:
        return "DEGRADED", reasons
    return "VERIFIED", ["No hash mismatches or critical audit intervals were detected in the observed evidence set."]


def evidence_confidence(states, coverage: list[Coverage], integrity: str, now: datetime) -> tuple[str, list[str]]:
    reasons: list[str] = []
    stale = any(now - aware(state.collected_at) > timedelta(hours=4) for state in states)
    partial = any(c.critical and c.completeness == "PARTIAL" for c in coverage)
    indirect = any(c.critical and c.current_state_visibility != "OBSERVED" for c in coverage)
    if integrity == "VERIFIED" and not stale and not partial and not indirect:
        return "HIGH", ["Current authoritative state is fresh, supported domains are complete, and evidence integrity is verified."]
    if indirect or stale or (integrity == "DEGRADED" and not partial):
        if indirect:
            reasons.append("One or more critical domains lack direct authoritative current-state visibility.")
        if stale:
            reasons.append("Authoritative state telemetry is older than the four-hour freshness policy.")
        if integrity == "DEGRADED":
            reasons.append("Evidence integrity is degraded.")
        return "LOW", reasons
    return "MEDIUM", ["Authoritative current state is available, but historical coverage contains a limited gap."]


def run_assessment(db: Session, incident_id: str, now: datetime | None = None) -> ClosureAssessment:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise KeyError(incident_id)
    now = now or datetime.now(timezone.utc)
    changes = db.scalars(select(IdentityChange).where(IdentityChange.incident_id == incident_id)).all()
    reconstruct_baseline(incident, list(changes))
    change_by_source = {c.source_event_id: c for c in changes}
    coverage = list(db.scalars(select(Coverage).where(Coverage.incident_id == incident_id)).all())
    states = MockEntraAdapter(db).list_authority(incident_id)
    integrity, integrity_why = evidence_integrity(db, incident_id, coverage)
    confidence, confidence_why = evidence_confidence(states, coverage, integrity, now)
    critical_not_observed = [c for c in coverage if c.critical and c.current_state_visibility == "NOT_OBSERVED"]
    critical_missing_history = [c for c in coverage if c.critical and c.historical_visibility == "NOT_OBSERVED"]
    active = []
    for state in states:
        change = change_by_source.get(state.source_event_id)
        attributable = change is not None and change.classification in {"INCIDENT_RELATED", "SUSPICIOUS"}
        if state.active and not state.approved and attributable and state.authority_type in SUPPORTED_AUTHORITY:
            active.append((state, change))
    if active:
        status = "CLOSURE_FAILED"
    elif critical_not_observed:
        status = "PARTIALLY_VERIFIED"
    elif critical_missing_history or integrity == "DEGRADED" or confidence == "LOW":
        status = "CLOSURE_UNVERIFIED"
    else:
        status = "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE"
    assessment = ClosureAssessment(
        incident_id=incident_id,
        status=status,
        residual_authority_count=len(active),
        verified_scope=[f"{c.domain}:{c.object_type}" for c in coverage if c.current_state_visibility == "OBSERVED"],
        unverified_scope=[f"{c.domain}:{c.object_type}" for c in coverage if c.current_state_visibility != "OBSERVED"],
        evidence_confidence=confidence,
        confidence_why=confidence_why,
        evidence_integrity=integrity,
        integrity_why=integrity_why,
        assessed_at=now,
    )
    db.add(assessment)
    db.flush()
    for state, change in active:
        finding = ResidualAuthority(
            assessment_id=assessment.assessment_id,
            incident_id=incident_id,
            authority_id=state.authority_id,
            origin_identity=state.origin_identity,
            actor=state.actor,
            authority_type=state.authority_type,
            target_resource=state.target_resource,
            authority_path=state.authority_path,
            created_or_modified_at=state.created_or_modified_at,
            incident_attribution="HIGH" if change.classification == "INCIDENT_RELATED" else "MEDIUM",
            current_state="ACTIVE",
            remediation_status=state.reported_remediation_status,
            exploitable_or_usable=True,
            confidence=confidence,
            confidence_why=confidence_why,
            severity=SUPPORTED_AUTHORITY[state.authority_type],
            explanation=f"{state.authority_type.replace('_', ' ').title()} remains active in authoritative Mock Entra state and is linked to {change.source_event_id} ({change.classification}).",
        )
        db.add(finding)
        db.flush()
        audit_payload = {
            "source_event_id": change.source_event_id,
            "actor": change.actor,
            "target": change.target,
            "change_type": change.change_type,
            "classification": change.classification,
        }
        current_payload = {
            "authority_id": state.authority_id,
            "active": state.active,
            "target": state.target_resource,
            "collected_at": aware(state.collected_at).isoformat(),
        }
        db.add_all([
            Evidence(
                incident_id=incident_id, related_finding=finding.residual_id, source="Mock Entra Audit",
                source_type="HISTORICAL_AUDIT", authoritative=False, immutable=True,
                collected_at=now, event_time=change.timestamp, raw_reference=change.source_event_id,
                content_hash=stable_hash(audit_payload), integrity_status="VERIFIED", confidence="HIGH",
                details=audit_payload,
            ),
            Evidence(
                incident_id=incident_id, related_finding=finding.residual_id, source="Mock Entra Authoritative API",
                source_type="CURRENT_STATE", authoritative=True, immutable=False,
                collected_at=state.collected_at, event_time=state.created_or_modified_at,
                raw_reference=f"mock://authority/{state.authority_id}", content_hash=stable_hash(current_payload),
                integrity_status="VERIFIED", confidence=confidence, details=current_payload,
            ),
        ])
    incident.status = status
    db.commit()
    db.refresh(assessment)
    return assessment
