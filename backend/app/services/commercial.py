from statistics import median
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import CommercialInterview


def commercial_metrics(db: Session) -> dict:
    rows = list(db.scalars(select(CommercialInterview)).all())
    real = [row for row in rows if row.data_type == "REAL"]
    synthetic = [row for row in rows if row.data_type != "REAL"]
    count = len(real)

    def percent(values: list[bool]) -> float | None:
        return round(sum(values) * 100 / len(values), 1) if values else None

    process_known = [r for r in real if r.current_process]
    manual = ["manual" in r.current_process.lower() for r in process_known]
    multi_console = [(r.number_of_tools or 0) > 1 for r in real if r.number_of_tools is not None]
    pain_scores = [r.pain_score for r in real if r.pain_score is not None]
    residual_known = [r.residual_authority_experience for r in real if r.residual_authority_experience is not None]
    pilot = [r for r in real if r.pilot_interest]
    wtp = [r for r in real if r.willingness_to_pay or r.budget_exists]
    threshold_checks = {
        "12_to_20_interviews": count >= 12,
        "manual_process_70_percent": (percent(manual) or 0) >= 70,
        "residual_access_50_percent": (percent(residual_known) or 0) >= 50,
        "pain_7_plus_60_percent": (percent([v >= 7 for v in pain_scores]) or 0) >= 60,
        "three_pilots": len(pilot) >= 3,
        "two_budget_or_wtp": len(wtp) >= 2,
    }
    return {
        "status": "VALIDATED_AGAINST_PREDEFINED_THRESHOLDS" if all(threshold_checks.values()) else "COMMERCIAL_VALIDATION_NOT_YET_ESTABLISHED",
        "real_interviews": count,
        "excluded_demo_or_synthetic": len(synthetic),
        "pain_score_median": median(pain_scores) if pain_scores else None,
        "manual_process_percent": percent(manual),
        "multi_console_percent": percent(multi_console),
        "residual_access_experience_percent": percent(residual_known),
        "pilot_commitments": len(pilot),
        "wtp_or_budget_evidence": len(wtp),
        "thresholds": threshold_checks,
    }

