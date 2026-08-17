from datetime import datetime, timedelta, timezone
from sqlalchemy import func, select
from app.models import ClosureAssessment, CommercialInterview, Coverage, Evidence, IdentityChange, IdentityEntity, Incident, ResidualAuthority
from app.services.lab import LAB_INCIDENT_ID


def test_health_and_authentication(client, commander_headers):
    assert client.get("/api/v1/health").json()["status"] == "healthy"
    assert client.get("/api/v1/incidents").status_code == 401
    assert client.get("/api/v1/incidents", headers={"Authorization": "Bearer invalid"}).status_code == 401
    assert client.get("/api/v1/incidents", headers=commander_headers).status_code == 200


def test_rbac_roles(client, commander_headers, analyst_headers, auditor_headers, admin_headers):
    assert client.post("/api/v1/lab/seed", headers=auditor_headers).status_code == 403
    assert client.post("/api/v1/lab/seed", headers=analyst_headers).status_code == 403
    assert client.post("/api/v1/lab/seed", headers=commander_headers).status_code == 200
    assert client.get("/api/v1/admin/integrations", headers=commander_headers).status_code == 403
    assert client.get("/api/v1/admin/integrations", headers=admin_headers).status_code == 200
    assert client.get("/api/v1/incidents", headers=auditor_headers).status_code == 200


def test_api_golden_scenario_and_report(client, commander_headers):
    h = commander_headers
    assert client.post("/api/v1/lab/seed", headers=h).status_code == 200
    assert client.post("/api/v1/lab/compromise", headers=h).status_code == 200
    assert client.post("/api/v1/lab/partial-remediation", headers=h).status_code == 200
    failed = client.post(f"/api/v1/incidents/{LAB_INCIDENT_ID}/assessments", headers=h)
    assert failed.status_code == 200
    body = failed.json()
    assert body["status"] == "CLOSURE_FAILED" and body["residual_authority_count"] == 1
    assert body["findings"][0]["evidence"][0]["event_time"]
    assert client.get(f"/api/v1/findings/{body['findings'][0]['residual_id']}", headers=h).status_code == 200
    report = client.get(f"/api/v1/incidents/{LAB_INCIDENT_ID}/report?format=html", headers=h)
    assert report.status_code == 200
    assert "CLOSURE FAILED" in report.text and "OAuth Grant" in report.text
    assert client.post("/api/v1/lab/final-remediation", headers=h).status_code == 200
    closed = client.post(f"/api/v1/incidents/{LAB_INCIDENT_ID}/assessments", headers=h).json()
    assert closed["status"] == "VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE"
    closed_report = client.get(f"/api/v1/incidents/{LAB_INCIDENT_ID}/report", headers=h).json()
    assert closed_report["assessment"]["residual_authority_count"] == 0
    assert any(row["authority_type"] == "OAUTH_GRANT" for row in closed_report["resolved_findings"])
    assert client.get(f"/api/v1/incidents/{LAB_INCIDENT_ID}/coverage", headers=h).status_code == 200
    assert client.get(f"/api/v1/incidents/{LAB_INCIDENT_ID}/timeline", headers=h).status_code == 200
    assert client.get(f"/api/v1/incidents/{LAB_INCIDENT_ID}/graph", headers=h).status_code == 200
    assert len(client.get(f"/api/v1/incidents/{LAB_INCIDENT_ID}/assessments", headers=h).json()) == 2


def test_empty_states_and_missing_objects(client, commander_headers):
    h = commander_headers
    assert client.get("/api/v1/dashboard", headers=h).json()["latest_incident"] is None
    for path in ["/incidents/nope", "/incidents/nope/coverage", "/findings/nope"]:
        assert client.get(f"/api/v1{path}", headers=h).status_code == 404
    assert client.get("/api/v1/incidents/nope/report", headers=h).status_code == 404


def test_incident_creation_validation_and_injection(client, analyst_headers):
    now = datetime.now(timezone.utc)
    valid = {"name": "Authorized identity case", "description": "<script>alert(1)</script>", "severity": "HIGH", "confirmed_compromise_time": now.isoformat(), "investigation_lookback_start": (now-timedelta(days=2)).isoformat(), "investigation_end": (now+timedelta(hours=1)).isoformat(), "affected_identities": ["user@example.test"], "critical_assets": []}
    response = client.post("/api/v1/incidents", headers=analyst_headers, json=valid)
    assert response.status_code == 201
    assert response.json()["description"] == "<script>alert(1)</script>"
    invalid = dict(valid, severity="IMPOSSIBLE")
    assert client.post("/api/v1/incidents", headers=analyst_headers, json=invalid).status_code == 422
    assert client.post("/api/v1/incidents", content="{bad", headers={**analyst_headers, "Content-Type": "application/json"}).status_code == 422
    assert client.get("/api/v1/incidents/' OR 1=1 --", headers=analyst_headers).status_code == 404
    long = dict(valid, name="x" * 201)
    assert client.post("/api/v1/incidents", headers=analyst_headers, json=long).status_code == 422


def test_database_relations_and_cascade(db):
    from app.services.lab import seed_clean, simulate_compromise, partial_remediation
    from app.services.verification import run_assessment
    incident = seed_clean(db); simulate_compromise(db); partial_remediation(db); run_assessment(db, LAB_INCIDENT_ID)
    assert incident.identities and incident.changes and incident.assessments
    assert incident.assessments[-1].findings[0].evidence
    db.delete(incident); db.commit()
    for model in [IdentityEntity, IdentityChange, ClosureAssessment, ResidualAuthority, Evidence, Coverage]:
        assert db.scalar(select(func.count()).select_from(model)) == 0


def test_report_escapes_untrusted_incident_text(client, analyst_headers, commander_headers):
    now = datetime.now(timezone.utc)
    payload = {"name": "<script>alert(1)</script>", "description": "x", "severity": "HIGH", "confirmed_compromise_time": now.isoformat(), "investigation_lookback_start": (now-timedelta(days=1)).isoformat(), "investigation_end": (now+timedelta(hours=1)).isoformat()}
    incident_id = client.post("/api/v1/incidents", headers=analyst_headers, json=payload).json()["incident_id"]
    client.post(f"/api/v1/incidents/{incident_id}/assessments", headers=commander_headers)
    text = client.get(f"/api/v1/incidents/{incident_id}/report?format=html", headers=commander_headers).text
    assert "<script>alert(1)</script>" not in text
    assert "&lt;script&gt;" in text


def test_commercial_real_only_guardrail(client, analyst_headers, commander_headers):
    base = {"organization_type": "Bank", "role": "DFIR Lead", "date": datetime.now(timezone.utc).isoformat(), "current_process": "Manual multi-console", "number_of_tools": 4, "pain_score": 9, "residual_authority_experience": True, "pilot_interest": True, "willingness_to_pay": True}
    for i in range(20):
        response = client.post("/api/v1/commercial/interviews", headers=analyst_headers, json={**base, "interview_id": f"demo-{i}", "data_type": "SYNTHETIC"})
        assert response.status_code == 201
    for i in range(3):
        assert client.post("/api/v1/commercial/interviews", headers=analyst_headers, json={**base, "interview_id": f"real-{i}", "data_type": "REAL"}).status_code == 201
    metrics = client.get("/api/v1/commercial/metrics", headers=commander_headers).json()
    assert metrics["real_interviews"] == 3
    assert metrics["excluded_demo_or_synthetic"] == 20
    assert metrics["status"] == "COMMERCIAL_VALIDATION_NOT_YET_ESTABLISHED"
    assert metrics["thresholds"]["12_to_20_interviews"] is False
