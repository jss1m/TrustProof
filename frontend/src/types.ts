export type Evidence = {
  evidence_id: string; source: string; source_type: string; authoritative: boolean; immutable: boolean;
  collected_at: string; event_time: string; raw_reference: string; content_hash: string;
  integrity_status: string; confidence: string; details: Record<string, unknown>;
}
export type Finding = {
  residual_id: string; authority_id: string; origin_identity: string; actor: string; authority_type: string; target_resource: string;
  authority_path: string[]; created_or_modified_at: string; incident_attribution: string; current_state: string;
  remediation_status: string; exploitable_or_usable: boolean; confidence: string; confidence_why: string[];
  severity: string; explanation: string; evidence: Evidence[];
}
export type Assessment = {
  assessment_id: string; status: string; residual_authority_count: number; verified_scope: string[];
  unverified_scope: string[]; evidence_confidence: string; confidence_why: string[];
  evidence_integrity: string; integrity_why: string[]; assessed_at: string; findings: Finding[];
}
export type Incident = {
  incident_id: string; name: string; description: string; severity: string; status: string;
  confirmed_compromise_time: string; investigation_lookback_start: string; investigation_end: string;
  trusted_baseline_boundary: string | null; containment_time: string | null; remediation_time: string | null;
  affected_identities: string[]; critical_assets: string[]; created_at: string;
  identities?: Array<{ entity_id: string; entity_type: string; display_name: string; external_id: string }>;
  latest_assessment?: Assessment | null;
}
export type Coverage = {
  coverage_id: string; domain: string; object_type: string; current_state_visibility: string;
  historical_visibility: string; log_window_days: number | null; required_log_window_days: number | null;
  completeness: string; blind_spot_reason: string | null; critical: boolean;
}
export type TimelineEvent = { type: string; time: string; label: string; classification?: string; event_id?: string }
export type GraphData = { nodes: Array<{ id: string; label: string; kind: string }>; edges: Array<{ source: string; target: string }> }
export type Dashboard = { open_incidents: number; status_counts: Record<string, number>; residual_authority_count: number; evidence_gaps: number; latest_incident: Incident | null }
export type AuthorityState = {
  authority_id: string; origin_identity: string; actor: string; authority_type: string; target_resource: string;
  authority_path: string[]; created_or_modified_at: string; source_event_id: string; active: boolean; approved: boolean;
  collected_at: string; reported_remediation_status: string;
}
export type LabState = { incident: Incident; authorities: AuthorityState[] }
export type CommercialMetrics = { status: string; real_interviews: number; excluded_demo_or_synthetic: number; pain_score_median: number | null; manual_process_percent: number | null; multi_console_percent: number | null; residual_access_experience_percent: number | null; pilot_commitments: number; wtp_or_budget_evidence: number; thresholds: Record<string, boolean> }
export type ReportData = { title: string; incident: Incident; assessment: Assessment; resolved_findings: Finding[]; coverage: Coverage[]; final_statement: string }
