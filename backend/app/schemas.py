from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class IncidentCreate(BaseModel):
    name: str = Field(min_length=3, max_length=200)
    description: str = Field(default="", max_length=4000)
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"] = "HIGH"
    confirmed_compromise_time: datetime
    investigation_lookback_start: datetime
    investigation_end: datetime
    affected_identities: list[str] = Field(default_factory=list, max_length=100)
    critical_assets: list[str] = Field(default_factory=list, max_length=100)

    @field_validator("investigation_end")
    @classmethod
    def validate_dates(cls, value, info):
        start = info.data.get("investigation_lookback_start")
        if start and value <= start:
            raise ValueError("investigation_end must be after lookback start")
        return value


class IncidentOut(ORMModel):
    incident_id: str
    name: str
    description: str
    severity: str
    status: str
    confirmed_compromise_time: datetime
    investigation_lookback_start: datetime
    investigation_end: datetime
    trusted_baseline_boundary: datetime | None
    containment_time: datetime | None
    remediation_time: datetime | None
    affected_identities: list[str]
    critical_assets: list[str]
    created_at: datetime


class CommercialInterviewCreate(BaseModel):
    interview_id: str = Field(pattern=r"^[A-Za-z0-9_-]{3,80}$")
    data_type: Literal["REAL", "SYNTHETIC", "DEMO"]
    organization_type: str = Field(min_length=2, max_length=80)
    role: str = Field(min_length=2, max_length=80)
    organization_size: str | None = Field(default=None, max_length=40)
    date: datetime
    current_process: str | None = Field(default=None, max_length=4000)
    number_of_tools: int | None = Field(default=None, ge=0, le=100)
    closure_time_hours: float | None = Field(default=None, ge=0, le=10000)
    pain_score: int | None = Field(default=None, ge=1, le=10)
    residual_authority_experience: bool | None = None
    audit_need: bool | None = None
    current_solution: str | None = Field(default=None, max_length=2000)
    satisfaction: int | None = Field(default=None, ge=1, le=10)
    pilot_interest: bool | None = None
    buyer: str | None = Field(default=None, max_length=120)
    budget_exists: bool | None = None
    willingness_to_pay: bool | None = None
    quoted_price_range: str | None = Field(default=None, max_length=120)
    key_quote: str | None = Field(default=None, max_length=4000)
    evidence_strength: str | None = Field(default=None, max_length=40)
    follow_up: str | None = Field(default=None, max_length=2000)


class APIMessage(BaseModel):
    message: str
    data: dict[str, Any] = Field(default_factory=dict)

