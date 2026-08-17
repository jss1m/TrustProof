from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from .base import AuthorityState
from ..models import AuthorityObject


class MockEntraAdapter:
    name = "mock-entra"

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _state(row: AuthorityObject) -> AuthorityState:
        return AuthorityState(
            authority_id=row.authority_id,
            origin_identity=row.origin_identity,
            actor=row.actor,
            authority_type=row.authority_type,
            target_resource=row.target_resource,
            authority_path=row.authority_path,
            created_or_modified_at=row.created_or_modified_at,
            source_event_id=row.source_event_id,
            active=row.active,
            approved=row.approved,
            collected_at=row.current_state_collected_at,
            reported_remediation_status=row.reported_remediation_status,
        )

    def list_authority(self, incident_id: str) -> list[AuthorityState]:
        rows = self.db.scalars(select(AuthorityObject).where(AuthorityObject.incident_id == incident_id)).all()
        return [self._state(row) for row in rows]

    def set_authority_active(self, incident_id: str, authority_id: str, active: bool, remediation_status: str = "REPORTED_SUCCESS") -> AuthorityState:
        row = self.db.scalar(select(AuthorityObject).where(
            AuthorityObject.incident_id == incident_id,
            AuthorityObject.authority_id == authority_id,
        ))
        if row is None:
            raise KeyError(authority_id)
        row.active = active
        row.reported_remediation_status = remediation_status
        row.current_state_collected_at = datetime.now(timezone.utc)
        self.db.flush()
        return self._state(row)

