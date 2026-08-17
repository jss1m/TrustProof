from __future__ import annotations
from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def uid(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:12]}"


class Incident(Base):
    __tablename__ = "incidents"
    incident_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="")
    severity: Mapped[str] = mapped_column(String(20), default="HIGH")
    status: Mapped[str] = mapped_column(String(80), default="OPEN")
    confirmed_compromise_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    investigation_lookback_start: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    investigation_end: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    trusted_baseline_boundary: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    containment_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    remediation_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    affected_identities: Mapped[list] = mapped_column(JSON, default=list)
    critical_assets: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    identities: Mapped[list[IdentityEntity]] = relationship(cascade="all, delete-orphan", back_populates="incident")
    changes: Mapped[list[IdentityChange]] = relationship(cascade="all, delete-orphan", back_populates="incident")
    assessments: Mapped[list[ClosureAssessment]] = relationship(cascade="all, delete-orphan", back_populates="incident")


class IdentityEntity(Base):
    __tablename__ = "identity_entities"
    entity_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.incident_id", ondelete="CASCADE"), index=True)
    entity_type: Mapped[str] = mapped_column(String(40))
    display_name: Mapped[str] = mapped_column(String(200))
    external_id: Mapped[str] = mapped_column(String(200))
    attributes: Mapped[dict] = mapped_column(JSON, default=dict)
    incident: Mapped[Incident] = relationship(back_populates="identities")


class IdentityChange(Base):
    __tablename__ = "identity_changes"
    event_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.incident_id", ondelete="CASCADE"), index=True)
    actor: Mapped[str] = mapped_column(String(200))
    target: Mapped[str] = mapped_column(String(200))
    change_type: Mapped[str] = mapped_column(String(80))
    before_state: Mapped[dict] = mapped_column(JSON, default=dict)
    after_state: Mapped[dict] = mapped_column(JSON, default=dict)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    source: Mapped[str] = mapped_column(String(100))
    source_event_id: Mapped[str] = mapped_column(String(160), unique=True)
    authorized_change_reference: Mapped[str | None] = mapped_column(String(120), nullable=True)
    inside_compromise_horizon: Mapped[bool] = mapped_column(Boolean, default=False)
    classification: Mapped[str] = mapped_column(String(40), default="UNKNOWN")
    classification_reason: Mapped[str] = mapped_column(Text, default="Not assessed")
    suspicious_score: Mapped[int] = mapped_column(Integer, default=0)
    incident: Mapped[Incident] = relationship(back_populates="changes")


class AuthorityObject(Base):
    """Authoritative provider state, deliberately separate from remediation claims."""
    __tablename__ = "authority_objects"
    authority_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.incident_id", ondelete="CASCADE"), index=True)
    origin_identity: Mapped[str] = mapped_column(String(200))
    actor: Mapped[str] = mapped_column(String(200))
    authority_type: Mapped[str] = mapped_column(String(80))
    target_resource: Mapped[str] = mapped_column(String(200))
    authority_path: Mapped[list] = mapped_column(JSON, default=list)
    created_or_modified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    source_event_id: Mapped[str] = mapped_column(String(160), index=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    approved: Mapped[bool] = mapped_column(Boolean, default=False)
    current_state_collected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    reported_remediation_status: Mapped[str] = mapped_column(String(40), default="NOT_REQUESTED")


class ClosureAssessment(Base):
    __tablename__ = "closure_assessments"
    assessment_id: Mapped[str] = mapped_column(String(80), primary_key=True, default=lambda: uid("ASM"))
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.incident_id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(80))
    residual_authority_count: Mapped[int] = mapped_column(Integer, default=0)
    verified_scope: Mapped[list] = mapped_column(JSON, default=list)
    unverified_scope: Mapped[list] = mapped_column(JSON, default=list)
    evidence_confidence: Mapped[str] = mapped_column(String(20))
    confidence_why: Mapped[list] = mapped_column(JSON, default=list)
    evidence_integrity: Mapped[str] = mapped_column(String(20))
    integrity_why: Mapped[list] = mapped_column(JSON, default=list)
    assessed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    incident: Mapped[Incident] = relationship(back_populates="assessments")
    findings: Mapped[list[ResidualAuthority]] = relationship(cascade="all, delete-orphan", back_populates="assessment")


class ResidualAuthority(Base):
    __tablename__ = "residual_authorities"
    residual_id: Mapped[str] = mapped_column(String(80), primary_key=True, default=lambda: uid("RA"))
    assessment_id: Mapped[str] = mapped_column(ForeignKey("closure_assessments.assessment_id", ondelete="CASCADE"), index=True)
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.incident_id", ondelete="CASCADE"), index=True)
    authority_id: Mapped[str] = mapped_column(String(80), index=True)
    origin_identity: Mapped[str] = mapped_column(String(200))
    actor: Mapped[str] = mapped_column(String(200))
    authority_type: Mapped[str] = mapped_column(String(80))
    target_resource: Mapped[str] = mapped_column(String(200))
    authority_path: Mapped[list] = mapped_column(JSON, default=list)
    created_or_modified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    incident_attribution: Mapped[str] = mapped_column(String(20))
    current_state: Mapped[str] = mapped_column(String(40))
    remediation_status: Mapped[str] = mapped_column(String(40))
    exploitable_or_usable: Mapped[bool] = mapped_column(Boolean)
    confidence: Mapped[str] = mapped_column(String(20))
    confidence_why: Mapped[list] = mapped_column(JSON, default=list)
    severity: Mapped[str] = mapped_column(String(20))
    explanation: Mapped[str] = mapped_column(Text)
    assessment: Mapped[ClosureAssessment] = relationship(back_populates="findings")
    evidence: Mapped[list[Evidence]] = relationship(cascade="all, delete-orphan", back_populates="finding")
    __table_args__ = (UniqueConstraint("assessment_id", "authority_id", name="uq_assessment_authority"),)


class Evidence(Base):
    __tablename__ = "evidence"
    evidence_id: Mapped[str] = mapped_column(String(80), primary_key=True, default=lambda: uid("EVD"))
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.incident_id", ondelete="CASCADE"), index=True)
    related_finding: Mapped[str | None] = mapped_column(ForeignKey("residual_authorities.residual_id", ondelete="CASCADE"), nullable=True, index=True)
    source: Mapped[str] = mapped_column(String(120))
    source_type: Mapped[str] = mapped_column(String(80))
    authoritative: Mapped[bool] = mapped_column(Boolean, default=False)
    immutable: Mapped[bool] = mapped_column(Boolean, default=False)
    collected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    event_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    raw_reference: Mapped[str] = mapped_column(String(240))
    content_hash: Mapped[str] = mapped_column(String(64))
    integrity_status: Mapped[str] = mapped_column(String(20), default="VERIFIED")
    confidence: Mapped[str] = mapped_column(String(20), default="HIGH")
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    finding: Mapped[ResidualAuthority | None] = relationship(back_populates="evidence")


class Coverage(Base):
    __tablename__ = "coverage"
    coverage_id: Mapped[str] = mapped_column(String(80), primary_key=True, default=lambda: uid("COV"))
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.incident_id", ondelete="CASCADE"), index=True)
    domain: Mapped[str] = mapped_column(String(100))
    object_type: Mapped[str] = mapped_column(String(100))
    current_state_visibility: Mapped[str] = mapped_column(String(30))
    historical_visibility: Mapped[str] = mapped_column(String(30))
    log_window_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    required_log_window_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    completeness: Mapped[str] = mapped_column(String(30))
    blind_spot_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    critical: Mapped[bool] = mapped_column(Boolean, default=True)


class CommercialInterview(Base):
    __tablename__ = "commercial_interviews"
    interview_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    data_type: Mapped[str] = mapped_column(String(20))
    organization_type: Mapped[str] = mapped_column(String(80))
    role: Mapped[str] = mapped_column(String(80))
    organization_size: Mapped[str | None] = mapped_column(String(40), nullable=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    current_process: Mapped[str | None] = mapped_column(Text, nullable=True)
    number_of_tools: Mapped[int | None] = mapped_column(Integer, nullable=True)
    closure_time_hours: Mapped[float | None] = mapped_column(Float, nullable=True)
    pain_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    residual_authority_experience: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    audit_need: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    current_solution: Mapped[str | None] = mapped_column(Text, nullable=True)
    satisfaction: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pilot_interest: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    buyer: Mapped[str | None] = mapped_column(String(120), nullable=True)
    budget_exists: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    willingness_to_pay: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    quoted_price_range: Mapped[str | None] = mapped_column(String(120), nullable=True)
    key_quote: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_strength: Mapped[str | None] = mapped_column(String(40), nullable=True)
    follow_up: Mapped[str | None] = mapped_column(Text, nullable=True)

