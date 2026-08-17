from datetime import timedelta
from time import perf_counter
from sqlalchemy.orm import Session
from ..models import IdentityChange, IdentityEntity
from .lab import BASE_TIME, LAB_INCIDENT_ID, add_authority_scenario, seed_clean
from .verification import run_assessment


def seed_large_demo(db: Session) -> dict:
    started = perf_counter()
    seed_clean(db)
    entities = []
    for index in range(500):
        entities.append(IdentityEntity(entity_id=f"PERF-USR-{index:04d}", incident_id=LAB_INCIDENT_ID, entity_type="USER", display_name=f"Synthetic User {index:04d}", external_id=f"user{index:04d}@performance.lab", attributes={"synthetic": True}))
    for prefix, entity_type, count in [("GRP", "GROUP", 50), ("APP", "APPLICATION", 20), ("SP", "SERVICE_PRINCIPAL", 20)]:
        for index in range(count):
            entities.append(IdentityEntity(entity_id=f"PERF-{prefix}-{index:03d}", incident_id=LAB_INCIDENT_ID, entity_type=entity_type, display_name=f"Synthetic {entity_type} {index:03d}", external_id=f"{prefix.lower()}-{index:03d}", attributes={"synthetic": True}))
    db.add_all(entities)
    changes = []
    for index in range(1000):
        timestamp = BASE_TIME - timedelta(days=5) + timedelta(minutes=index * 3)
        changes.append(IdentityChange(
            event_id=f"PERF-EVT-{index:05d}", incident_id=LAB_INCIDENT_ID, actor="approved.automation@trustproof.lab",
            target=f"user{index % 500:04d}@performance.lab", change_type="UPDATE_PROFILE",
            before_state={"revision": index}, after_state={"revision": index + 1, "approval_valid": True},
            timestamp=timestamp, source="Mock Entra Audit", source_event_id=f"PERF-SRC-{index:05d}",
            authorized_change_reference=f"CHG-PERF-{index:05d}",
        ))
    db.add_all(changes)
    db.commit()
    add_authority_scenario(db, "DERIVED_ROLE_PATH", derived=True)
    return {"identities": len(entities) + 6, "events": len(changes) + 1, "seed_seconds": round(perf_counter() - started, 4)}


def measure_large_demo(db: Session) -> dict:
    seeded = seed_large_demo(db)
    started = perf_counter()
    assessment = run_assessment(db, LAB_INCIDENT_ID)
    assessment_seconds = round(perf_counter() - started, 4)
    return {**seeded, "assessment_seconds": assessment_seconds, "status": assessment.status, "residual_authority_count": assessment.residual_authority_count}

