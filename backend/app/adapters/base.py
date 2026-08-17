from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class AuthorityState:
    authority_id: str
    origin_identity: str
    actor: str
    authority_type: str
    target_resource: str
    authority_path: list[str]
    created_or_modified_at: datetime
    source_event_id: str
    active: bool
    approved: bool
    collected_at: datetime
    reported_remediation_status: str


class IdentityProviderAdapter(Protocol):
    name: str

    def list_authority(self, incident_id: str) -> list[AuthorityState]: ...
    def set_authority_active(self, incident_id: str, authority_id: str, active: bool, remediation_status: str) -> AuthorityState: ...


class MicrosoftGraphAdapter:
    """Safe V1 skeleton. No network calls or credential handling are implemented."""
    name = "microsoft-graph"

    def __init__(self, *_args, **_kwargs):
        raise RuntimeError("MicrosoftGraphAdapter is not configured in V1; use MockEntraAdapter")

