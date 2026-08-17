from datetime import timezone
from .timeutils import aware
from ..models import IdentityChange, Incident


def classify_change(incident: Incident, change: IdentityChange) -> tuple[str, str, int, bool]:
    ts = aware(change.timestamp)
    lookback = aware(incident.investigation_lookback_start)
    end = aware(incident.investigation_end)
    inside = lookback <= ts <= end
    if change.authorized_change_reference and change.after_state.get("approval_valid") is True:
        return "KNOWN_LEGITIMATE", "Valid approved change record corroborates actor, target, and time window.", 0, inside
    if ts < lookback:
        return "INSUFFICIENT_EVIDENCE", "Change predates the investigated lookback; it is not automatically trusted.", 25, False
    if inside and change.after_state.get("incident_actor") is True:
        return "INCIDENT_RELATED", "Actor and provider event fall inside the compromise horizon without valid approval.", 95, True
    if inside and not change.authorized_change_reference:
        return "SUSPICIOUS", "Change is inside the compromise horizon and no approved change record was found.", 70, True
    return "UNKNOWN", "Available evidence does not establish legitimacy or incident attribution.", 40, inside


def reconstruct_baseline(incident: Incident, changes: list[IdentityChange]) -> None:
    for change in changes:
        classification, reason, score, inside = classify_change(incident, change)
        change.classification = classification
        change.classification_reason = reason
        change.suspicious_score = score
        change.inside_compromise_horizon = inside

