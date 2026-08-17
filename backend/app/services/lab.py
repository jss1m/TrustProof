from datetime import datetime, timedelta, timezone
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from ..adapters.mock_entra import MockEntraAdapter
from ..models import AuthorityObject, ClosureAssessment, Coverage, Evidence, IdentityChange, IdentityEntity, Incident, ResidualAuthority

LAB_INCIDENT_ID = "INC-TRUSTPROOF-LAB-001"
# Fixed synthetic clock for reproducible lab events, deliberately earlier than validation runs on 2026-08-17.
BASE_TIME = datetime(2026, 8, 17, 6, 0, tzinfo=timezone.utc)

AUTHORITY_DEFINITIONS = [
    ("AUTH-MFA-001", "AUTHENTICATION_METHOD", "alice@trustproof.lab", ["alice@trustproof.lab", "Malicious MFA method"], "EVT-01830"),
    ("AUTH-OAUTH-001", "OAUTH_GRANT", "Executive-Mailbox", ["alice@trustproof.lab", "Finance-OAuth-App", "Mail.ReadWrite", "Executive-Mailbox"], "EVT-01831"),
    ("AUTH-SP-001", "SERVICE_PRINCIPAL_CREDENTIAL", "Payments-Prod", ["alice@trustproof.lab", "svc-payments", "New credential", "Payments-Prod"], "EVT-01832"),
    ("AUTH-GROUP-001", "PRIVILEGED_GROUP_MEMBERSHIP", "Payments-Prod", ["alice@trustproof.lab", "bob@trustproof.lab", "Payments Administrators", "Payments-Prod"], "EVT-01833"),
]


def reset_lab(db: Session) -> None:
    incident = db.get(Incident, LAB_INCIDENT_ID)
    if incident:
        db.delete(incident)
        db.commit()


def seed_clean(db: Session) -> Incident:
    reset_lab(db)
    incident = Incident(
        incident_id=LAB_INCIDENT_ID,
        name="Finance identity compromise — TrustProof Lab Bank",
        description="Synthetic, authorized identity-incident closure scenario. No real tenant or credentials are used.",
        severity="CRITICAL", status="READY",
        confirmed_compromise_time=BASE_TIME + timedelta(hours=1),
        investigation_lookback_start=BASE_TIME - timedelta(days=7),
        investigation_end=BASE_TIME + timedelta(hours=6),
        trusted_baseline_boundary=BASE_TIME - timedelta(days=14),
        affected_identities=["alice@trustproof.lab"],
        critical_assets=["Executive-Mailbox", "Payments-Prod"],
    )
    db.add(incident)
    # Establish the parent row before dependent scope records; SQLite FK checks stay enabled in tests and runtime.
    db.flush()
    entities = [
        ("USR-ALICE", "USER", "Alice — Finance Employee", "alice@trustproof.lab"),
        ("USR-BOB", "USER", "Bob — Identity Admin", "bob@trustproof.lab"),
        ("SVC-PAY", "SERVICE_ACCOUNT", "svc-payments", "svc-payments"),
        ("APP-FIN", "APPLICATION", "Finance-OAuth-App", "Finance-OAuth-App"),
        ("MBX-EXEC", "MAILBOX", "Executive-Mailbox", "Executive-Mailbox"),
        ("RES-PAY", "RESOURCE", "Payments-Prod", "Payments-Prod"),
    ]
    db.add_all([IdentityEntity(entity_id=eid, incident_id=LAB_INCIDENT_ID, entity_type=typ, display_name=name, external_id=external, attributes={"synthetic": True}) for eid, typ, name, external in entities])
    coverage_types = ["Users", "Privileged Roles", "OAuth Grants", "Service Principals", "Authentication Methods", "Mailbox Delegation", "Historical Audit"]
    db.add_all([Coverage(
        incident_id=LAB_INCIDENT_ID, domain="Microsoft Entra / M365", object_type=obj,
        current_state_visibility="OBSERVED", historical_visibility="OBSERVED", log_window_days=30,
        required_log_window_days=30, completeness="COMPLETE", critical=True,
    ) for obj in coverage_types])
    db.commit()
    return incident


def simulate_compromise(db: Session, incident_id: str = LAB_INCIDENT_ID) -> None:
    incident = db.get(Incident, incident_id)
    if not incident:
        raise KeyError(incident_id)
    for index, (aid, authority_type, target, path, event_id) in enumerate(AUTHORITY_DEFINITIONS):
        if db.get(AuthorityObject, aid):
            continue
        timestamp = BASE_TIME + timedelta(hours=1, minutes=10 + index * 4)
        db.add(IdentityChange(
            event_id=event_id, incident_id=incident_id, actor="alice@trustproof.lab", target=target,
            change_type=f"ADD_{authority_type}", before_state={"present": False},
            after_state={"present": True, "incident_actor": True}, timestamp=timestamp,
            source="Mock Entra Audit", source_event_id=event_id, authorized_change_reference=None,
        ))
        db.add(AuthorityObject(
            authority_id=aid, incident_id=incident_id, origin_identity="alice@trustproof.lab",
            actor="alice@trustproof.lab", authority_type=authority_type, target_resource=target,
            authority_path=path, created_or_modified_at=timestamp, source_event_id=event_id,
            active=True, approved=False, current_state_collected_at=datetime.now(timezone.utc),
        ))
    incident.status = "CONTAINED"
    incident.containment_time = BASE_TIME + timedelta(hours=3)
    db.commit()


def partial_remediation(db: Session, incident_id: str = LAB_INCIDENT_ID) -> None:
    adapter = MockEntraAdapter(db)
    for authority_id in ["AUTH-MFA-001", "AUTH-SP-001", "AUTH-GROUP-001"]:
        adapter.set_authority_active(incident_id, authority_id, False, "REPORTED_SUCCESS")
    oauth = db.get(AuthorityObject, "AUTH-OAUTH-001")
    if oauth:
        oauth.reported_remediation_status = "REPORTED_SUCCESS"
        oauth.current_state_collected_at = datetime.now(timezone.utc)
    incident = db.get(Incident, incident_id)
    incident.remediation_time = BASE_TIME + timedelta(hours=4)
    incident.status = "REMEDIATION_REPORTED_SUCCESS"
    db.commit()


def final_remediation(db: Session, incident_id: str = LAB_INCIDENT_ID) -> None:
    MockEntraAdapter(db).set_authority_active(incident_id, "AUTH-OAUTH-001", False, "REPORTED_SUCCESS")
    db.commit()


def add_authority_scenario(db: Session, authority_type: str, approved: bool = False, derived: bool = False) -> AuthorityObject:
    incident = db.get(Incident, LAB_INCIDENT_ID) or seed_clean(db)
    token = authority_type.replace("_", "-")
    event_id = f"EVT-{token}-TEST"
    existing = db.scalar(select(AuthorityObject).where(AuthorityObject.source_event_id == event_id))
    if existing:
        return existing
    timestamp = BASE_TIME + timedelta(minutes=70)
    path = ["alice@trustproof.lab", "Group B", "Role C", "Resource D"] if derived else ["alice@trustproof.lab", authority_type, "Target Resource"]
    db.add(IdentityChange(
        event_id=event_id, incident_id=LAB_INCIDENT_ID, actor="alice@trustproof.lab", target="Target Resource",
        change_type=f"ADD_{authority_type}", before_state={}, after_state={"incident_actor": not approved, "approval_valid": approved},
        timestamp=timestamp, source="Mock Entra Audit", source_event_id=event_id,
        authorized_change_reference="CHG-APPROVED-001" if approved else None,
    ))
    authority = AuthorityObject(
        authority_id=f"AUTH-{token}-TEST", incident_id=LAB_INCIDENT_ID, origin_identity="alice@trustproof.lab",
        actor="alice@trustproof.lab", authority_type=authority_type, target_resource="Resource D" if derived else "Target Resource",
        authority_path=path, created_or_modified_at=timestamp, source_event_id=event_id, active=True,
        approved=approved, current_state_collected_at=datetime.now(timezone.utc),
    )
    db.add(authority)
    db.commit()
    return authority
