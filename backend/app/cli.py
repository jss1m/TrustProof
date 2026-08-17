import argparse
import json
from sqlalchemy import select
from .database import Base, SessionLocal, engine
from .models import Coverage
from .services.lab import LAB_INCIDENT_ID, final_remediation, partial_remediation, seed_clean, simulate_compromise
from .services.performance import measure_large_demo
from .services.verification import run_assessment


def print_assessment(assessment):
    print(json.dumps({
        "assessment_id": assessment.assessment_id,
        "status": assessment.status,
        "residual_authority_count": assessment.residual_authority_count,
        "evidence_confidence": assessment.evidence_confidence,
        "evidence_integrity": assessment.evidence_integrity,
        "findings": [f.authority_type for f in assessment.findings],
    }, indent=2))


def main():
    parser = argparse.ArgumentParser(description="TrustProof authorized local lab CLI")
    parser.add_argument("command", choices=["init-db", "seed", "compromise", "partial-remediation", "verify", "final-remediation", "golden", "missing-evidence", "partial-coverage", "large-demo"])
    args = parser.parse_args()
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if args.command == "init-db":
            print("Database initialized")
        elif args.command == "seed":
            print(seed_clean(db).incident_id)
        elif args.command == "compromise":
            simulate_compromise(db); print("Synthetic compromise created")
        elif args.command == "partial-remediation":
            partial_remediation(db); print("Partial remediation reported; OAuth grant deliberately remains active")
        elif args.command == "verify":
            print_assessment(run_assessment(db, LAB_INCIDENT_ID))
        elif args.command == "final-remediation":
            final_remediation(db); print("OAuth grant removed from authoritative Mock Entra state")
        elif args.command == "golden":
            seed_clean(db); print("CLEAN"); print_assessment(run_assessment(db, LAB_INCIDENT_ID))
            simulate_compromise(db); partial_remediation(db); print("PARTIAL_REMEDIATION"); print_assessment(run_assessment(db, LAB_INCIDENT_ID))
            final_remediation(db); print("FULL_REMEDIATION"); print_assessment(run_assessment(db, LAB_INCIDENT_ID))
        elif args.command == "missing-evidence":
            seed_clean(db)
            row = db.scalar(select(Coverage).where(Coverage.incident_id == LAB_INCIDENT_ID, Coverage.object_type == "Historical Audit"))
            row.historical_visibility = "NOT_OBSERVED"; row.completeness = "NOT_OBSERVED"; row.blind_spot_reason = "Synthetic audit collection outage during the compromise horizon"
            db.commit(); print_assessment(run_assessment(db, LAB_INCIDENT_ID))
        elif args.command == "partial-coverage":
            seed_clean(db)
            db.add(Coverage(incident_id=LAB_INCIDENT_ID, domain="Legacy IAM", object_type="All identity authority", current_state_visibility="NOT_OBSERVED", historical_visibility="NOT_OBSERVED", completeness="NOT_OBSERVED", blind_spot_reason="No V1 adapter", critical=True))
            db.commit(); print_assessment(run_assessment(db, LAB_INCIDENT_ID))
        elif args.command == "large-demo":
            print(json.dumps(measure_large_demo(db), indent=2))


if __name__ == "__main__":
    main()
