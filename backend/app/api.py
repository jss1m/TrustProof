from datetime import datetime, timezone
from html import escape
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from .adapters.mock_entra import MockEntraAdapter
from .database import get_db
from .models import AuthorityObject, ClosureAssessment, CommercialInterview, Coverage, Evidence, IdentityChange, Incident, ResidualAuthority
from .schemas import CommercialInterviewCreate, IncidentCreate
from .security import Role, require_roles
from .services.commercial import commercial_metrics
from .services.lab import LAB_INCIDENT_ID, final_remediation, partial_remediation, seed_clean, simulate_compromise
from .services.verification import run_assessment

router = APIRouter(prefix="/api/v1")
read_access = require_roles(Role.ANALYST, Role.INCIDENT_COMMANDER, Role.AUDITOR, Role.ADMINISTRATOR)
investigate_access = require_roles(Role.ANALYST, Role.INCIDENT_COMMANDER, Role.ADMINISTRATOR)
command_access = require_roles(Role.INCIDENT_COMMANDER, Role.ADMINISTRATOR)
admin_access = require_roles(Role.ADMINISTRATOR)


def incident_dict(row: Incident) -> dict:
    return {column.name: getattr(row, column.name) for column in row.__table__.columns}


def assessment_dict(row: ClosureAssessment, include_findings: bool = True) -> dict:
    payload = {column.name: getattr(row, column.name) for column in row.__table__.columns}
    if include_findings:
        payload["findings"] = [finding_dict(f) for f in row.findings]
    return payload


def finding_dict(row: ResidualAuthority) -> dict:
    payload = {column.name: getattr(row, column.name) for column in row.__table__.columns}
    payload["evidence"] = [{column.name: getattr(item, column.name) for column in item.__table__.columns} for item in row.evidence]
    return payload


def get_incident_or_404(db: Session, incident_id: str) -> Incident:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.get("/health")
async def health():
    return {"status": "healthy", "service": "trustproof", "time": datetime.now(timezone.utc)}


@router.get("/dashboard", dependencies=[Depends(read_access)])
async def dashboard(db: Session = Depends(get_db)):
    incidents = list(db.scalars(select(Incident).order_by(Incident.created_at.desc())).all())
    statuses = {key: 0 for key in ["CLOSURE_FAILED", "PARTIALLY_VERIFIED", "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE", "CLOSURE_UNVERIFIED"]}
    for incident in incidents:
        if incident.status in statuses:
            statuses[incident.status] += 1
    latest = None
    if incidents:
        latest = db.scalar(select(ClosureAssessment).where(ClosureAssessment.incident_id == incidents[0].incident_id).order_by(ClosureAssessment.assessed_at.desc()))
    return {
        "open_incidents": len([i for i in incidents if i.status != "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE"]),
        "status_counts": statuses,
        "residual_authority_count": latest.residual_authority_count if latest else 0,
        "evidence_gaps": db.scalar(select(func.count()).select_from(Coverage).where(Coverage.completeness != "COMPLETE")) or 0,
        "latest_incident": incident_dict(incidents[0]) if incidents else None,
    }


@router.post("/incidents", status_code=201, dependencies=[Depends(investigate_access)])
async def create_incident(body: IncidentCreate, db: Session = Depends(get_db)):
    incident = Incident(incident_id=f"INC-{uuid4().hex[:12].upper()}", status="OPEN", **body.model_dump())
    db.add(incident)
    db.commit()
    return incident_dict(incident)


@router.get("/incidents", dependencies=[Depends(read_access)])
async def list_incidents(db: Session = Depends(get_db)):
    return [incident_dict(row) for row in db.scalars(select(Incident).order_by(Incident.created_at.desc())).all()]


@router.get("/incidents/{incident_id}", dependencies=[Depends(read_access)])
async def incident_detail(incident_id: str, db: Session = Depends(get_db)):
    incident = get_incident_or_404(db, incident_id)
    latest = db.scalar(select(ClosureAssessment).options(selectinload(ClosureAssessment.findings).selectinload(ResidualAuthority.evidence)).where(ClosureAssessment.incident_id == incident_id).order_by(ClosureAssessment.assessed_at.desc()))
    return {
        **incident_dict(incident),
        "identities": [{column.name: getattr(item, column.name) for column in item.__table__.columns} for item in incident.identities],
        "latest_assessment": assessment_dict(latest) if latest else None,
    }


@router.get("/incidents/{incident_id}/timeline", dependencies=[Depends(read_access)])
async def timeline(incident_id: str, db: Session = Depends(get_db)):
    incident = get_incident_or_404(db, incident_id)
    events = [
        {"type": "TRUSTED_BASELINE_BOUNDARY", "time": incident.trusted_baseline_boundary, "label": "Evidence-supported baseline boundary"},
        {"type": "LOOKBACK_START", "time": incident.investigation_lookback_start, "label": "Investigation lookback begins"},
        {"type": "CONFIRMED_COMPROMISE", "time": incident.confirmed_compromise_time, "label": "Earliest confirmed malicious activity"},
        {"type": "CONTAINMENT", "time": incident.containment_time, "label": "Containment recorded"},
        {"type": "REMEDIATION", "time": incident.remediation_time, "label": "Remediation reported"},
    ]
    changes = db.scalars(select(IdentityChange).where(IdentityChange.incident_id == incident_id).order_by(IdentityChange.timestamp)).all()
    events.extend({"type": "IDENTITY_CHANGE", "time": c.timestamp, "label": c.change_type, "classification": c.classification, "event_id": c.event_id} for c in changes)
    assessments = db.scalars(select(ClosureAssessment).where(ClosureAssessment.incident_id == incident_id).order_by(ClosureAssessment.assessed_at)).all()
    events.extend({"type": "VERIFICATION", "time": a.assessed_at, "label": a.status, "assessment_id": a.assessment_id} for a in assessments)
    return sorted([e for e in events if e["time"] is not None], key=lambda e: e["time"])


@router.post("/incidents/{incident_id}/assessments", dependencies=[Depends(command_access)])
async def assess(incident_id: str, db: Session = Depends(get_db)):
    get_incident_or_404(db, incident_id)
    return assessment_dict(run_assessment(db, incident_id))


@router.get("/incidents/{incident_id}/assessments", dependencies=[Depends(read_access)])
async def assessments(incident_id: str, db: Session = Depends(get_db)):
    get_incident_or_404(db, incident_id)
    rows = db.scalars(select(ClosureAssessment).where(ClosureAssessment.incident_id == incident_id).order_by(ClosureAssessment.assessed_at.desc())).all()
    return [assessment_dict(row, include_findings=False) for row in rows]


@router.get("/incidents/{incident_id}/findings", dependencies=[Depends(read_access)])
async def findings(incident_id: str, db: Session = Depends(get_db)):
    get_incident_or_404(db, incident_id)
    latest = db.scalar(select(ClosureAssessment).where(ClosureAssessment.incident_id == incident_id).order_by(ClosureAssessment.assessed_at.desc()))
    if not latest:
        return []
    rows = db.scalars(select(ResidualAuthority).options(selectinload(ResidualAuthority.evidence)).where(ResidualAuthority.assessment_id == latest.assessment_id)).all()
    return [finding_dict(row) for row in rows]


@router.get("/findings/{finding_id}", dependencies=[Depends(read_access)])
async def finding(finding_id: str, db: Session = Depends(get_db)):
    row = db.scalar(select(ResidualAuthority).options(selectinload(ResidualAuthority.evidence)).where(ResidualAuthority.residual_id == finding_id))
    if row is None:
        raise HTTPException(status_code=404, detail="Finding not found")
    return finding_dict(row)


@router.get("/incidents/{incident_id}/coverage", dependencies=[Depends(read_access)])
async def coverage(incident_id: str, db: Session = Depends(get_db)):
    get_incident_or_404(db, incident_id)
    rows = db.scalars(select(Coverage).where(Coverage.incident_id == incident_id).order_by(Coverage.domain, Coverage.object_type)).all()
    return [{column.name: getattr(row, column.name) for column in row.__table__.columns} for row in rows]


@router.get("/incidents/{incident_id}/graph", dependencies=[Depends(read_access)])
async def graph(incident_id: str, db: Session = Depends(get_db)):
    get_incident_or_404(db, incident_id)
    latest = db.scalar(select(ClosureAssessment).where(ClosureAssessment.incident_id == incident_id).order_by(ClosureAssessment.assessed_at.desc()))
    if latest:
        authorities = db.scalars(select(ResidualAuthority).where(ResidualAuthority.assessment_id == latest.assessment_id)).all()
        paths = [row.authority_path for row in authorities]
    else:
        paths = []
    nodes, edges = {}, set()
    for path in paths:
        for index, label in enumerate(path):
            node_id = label.lower().replace(" ", "-").replace("@", "-").replace(".", "-")
            nodes[node_id] = {"id": node_id, "label": label, "kind": "identity" if index == 0 else "resource" if index == len(path) - 1 else "authority"}
            if index:
                previous = path[index - 1].lower().replace(" ", "-").replace("@", "-").replace(".", "-")
                edges.add((previous, node_id))
    return {"nodes": list(nodes.values()), "edges": [{"source": a, "target": b} for a, b in sorted(edges)]}


@router.get("/incidents/{incident_id}/report", dependencies=[Depends(read_access)])
async def report(incident_id: str, format: str = "json", db: Session = Depends(get_db)):
    incident = get_incident_or_404(db, incident_id)
    latest = db.scalar(select(ClosureAssessment).options(selectinload(ClosureAssessment.findings).selectinload(ResidualAuthority.evidence)).where(ClosureAssessment.incident_id == incident_id).order_by(ClosureAssessment.assessed_at.desc()))
    if latest is None:
        raise HTTPException(status_code=409, detail="Run an assessment before generating a report")
    coverage_rows = db.scalars(select(Coverage).where(Coverage.incident_id == incident_id)).all()
    current_states = {row.authority_id: row.active for row in db.scalars(select(AuthorityObject).where(AuthorityObject.incident_id == incident_id)).all()}
    historical_rows = db.scalars(select(ResidualAuthority).where(ResidualAuthority.incident_id == incident_id).order_by(ResidualAuthority.created_or_modified_at.desc())).all()
    resolved_by_authority = {}
    for row in historical_rows:
        if current_states.get(row.authority_id) is False and row.authority_id not in resolved_by_authority:
            resolved_by_authority[row.authority_id] = row
    resolved = list(resolved_by_authority.values())
    payload = {
        "title": "TrustProof Closure Assurance Report", "incident": incident_dict(incident),
        "assessment": assessment_dict(latest),
        "resolved_findings": [finding_dict(row) for row in resolved],
        "coverage": [{column.name: getattr(row, column.name) for column in row.__table__.columns} for row in coverage_rows],
        "final_statement": "No incident-attributable residual authority was detected within the verified scope based on the evidence available at assessment time." if latest.status == "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE" else "Closure cannot be asserted because active residual authority or material evidence limitations remain.",
    }
    if format != "html":
        return payload
    findings_html = "".join(f"<li><strong>{escape(f.authority_type)}</strong> → {escape(f.target_resource)} ({escape(f.current_state)})</li>" for f in latest.findings) or "<li>None detected in this assessment.</li>"
    resolved_html = "".join(f"<li><strong>{escape(f.authority_type)}</strong> → {escape(f.target_resource)} (confirmed absent in current state)</li>" for f in resolved) or "<li>None.</li>"
    coverage_html = "".join(f"<tr><td>{escape(c.domain)}</td><td>{escape(c.object_type)}</td><td>{escape(c.current_state_visibility)}</td><td>{escape(c.completeness)}</td></tr>" for c in coverage_rows)
    html = f"""<!doctype html><html><head><meta charset='utf-8'><title>TrustProof Report</title><style>body{{font-family:Inter,Arial;color:#152238;max-width:1000px;margin:40px auto;padding:0 24px}}header{{border-bottom:4px solid #23b6a4}}.status{{padding:12px;background:#eef5f7;font-weight:700}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccd6df;padding:8px;text-align:left}}small{{color:#66788a}}</style></head><body><header><h1>TrustProof Closure Assurance Report</h1><p>Independent · Incident-scoped · Evidence-backed</p></header><h2>{escape(incident.name)}</h2><p class='status'>{escape(latest.status.replace('_', ' '))}</p><p>Incident: {escape(incident.incident_id)} · Assessed: {escape(latest.assessed_at.isoformat())}</p><h3>Residual Authority Findings</h3><ul>{findings_html}</ul><h3>Resolved findings</h3><ul>{resolved_html}</ul><h3>Evidence posture</h3><p>Confidence: {escape(latest.evidence_confidence)} · Integrity: {escape(latest.evidence_integrity)}</p><h3>Coverage map</h3><table><tr><th>Domain</th><th>Object</th><th>Current state</th><th>Completeness</th></tr>{coverage_html}</table><h3>Closure statement</h3><p>{escape(payload['final_statement'])}</p><small>This report does not claim complete attacker removal or safety beyond the observed scope.</small></body></html>"""
    return Response(html, media_type="text/html", headers={"Content-Disposition": f"inline; filename={incident_id}-closure-report.html"})


@router.post("/lab/seed", dependencies=[Depends(command_access)])
async def lab_seed(db: Session = Depends(get_db)):
    return incident_dict(seed_clean(db))


@router.post("/lab/compromise", dependencies=[Depends(command_access)])
async def lab_compromise(db: Session = Depends(get_db)):
    simulate_compromise(db)
    return {"message": "Synthetic compromise events created from provider state changes", "incident_id": LAB_INCIDENT_ID}


@router.post("/lab/partial-remediation", dependencies=[Depends(command_access)])
async def lab_partial_remediation(db: Session = Depends(get_db)):
    try:
        partial_remediation(db)
    except KeyError:
        raise HTTPException(status_code=409, detail="Seed and simulate the lab first")
    return {"message": "Three authority objects removed; OAuth grant reports success but remains active", "incident_id": LAB_INCIDENT_ID}


@router.post("/lab/final-remediation", dependencies=[Depends(command_access)])
async def lab_final_remediation(db: Session = Depends(get_db)):
    try:
        final_remediation(db)
    except KeyError:
        raise HTTPException(status_code=409, detail="Seed and simulate the lab first")
    return {"message": "OAuth grant removed from authoritative Mock Entra state", "incident_id": LAB_INCIDENT_ID}


@router.get("/lab/state", dependencies=[Depends(read_access)])
async def lab_state(db: Session = Depends(get_db)):
    incident = get_incident_or_404(db, LAB_INCIDENT_ID)
    states = MockEntraAdapter(db).list_authority(LAB_INCIDENT_ID)
    return {"incident": incident_dict(incident), "authorities": [state.__dict__ for state in states]}


@router.post("/commercial/interviews", status_code=201, dependencies=[Depends(investigate_access)])
async def add_interview(body: CommercialInterviewCreate, db: Session = Depends(get_db)):
    if db.get(CommercialInterview, body.interview_id):
        raise HTTPException(status_code=409, detail="Interview ID already exists")
    row = CommercialInterview(**body.model_dump())
    db.add(row)
    db.commit()
    return {column.name: getattr(row, column.name) for column in row.__table__.columns}


@router.get("/commercial/metrics", dependencies=[Depends(read_access)])
async def get_commercial_metrics(db: Session = Depends(get_db)):
    return commercial_metrics(db)


@router.get("/admin/integrations", dependencies=[Depends(admin_access)])
async def integrations():
    return [{"name": "Mock Entra", "mode": "LOCAL_SYNTHETIC", "permissions": "READ_ONLY_VERIFICATION", "status": "READY"}, {"name": "Microsoft Graph", "mode": "SKELETON_ONLY", "status": "NOT_CONFIGURED"}]
