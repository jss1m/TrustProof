import { useCallback, useEffect, useMemo, useState } from 'react'
import { Activity, AlertTriangle, ArrowRight, Boxes, CheckCircle2, ChevronRight, CircleDot, Database, ExternalLink, FileCheck2, Fingerprint, FlaskConical, Gauge, LayoutDashboard, LockKeyhole, Presentation, RefreshCw, Search, ShieldCheck, Waypoints } from 'lucide-react'
import { api, post } from './api'
import type { Assessment, CommercialMetrics, Coverage, Dashboard, Finding, GraphData, Incident, LabState, ReportData, TimelineEvent } from './types'

type View = 'demo' | 'overview' | 'incident' | 'evidence' | 'coverage' | 'report' | 'validation'
const labels: Record<string, string> = {
  CLOSURE_FAILED: 'Closure failed', PARTIALLY_VERIFIED: 'Partially verified', CLOSURE_UNVERIFIED: 'Closure unverified',
  VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE: 'Verified closed within observed scope',
}
const human = (value?: string) => labels[value ?? ''] ?? value?.replaceAll('_', ' ').toLowerCase() ?? 'Not assessed'
const time = (value?: string | null) => value ? new Intl.DateTimeFormat('en', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value)) : 'Not recorded'
const tone = (value?: string) => value?.includes('FAILED') || value === 'CRITICAL' || value === 'ACTIVE' ? 'danger' : value?.includes('VERIFIED_CLOSED') || value === 'COMPLETE' || value === 'VERIFIED' || value === 'HIGH' ? 'success' : 'warning'

function Badge({ value }: { value: string }) { return <span className={`badge ${tone(value)}`}>{human(value)}</span> }
function Spinner() { return <div className="state"><RefreshCw className="spin" /> Loading authoritative state…</div> }
function ErrorState({ message, retry }: { message: string; retry: () => void }) { return <div className="state error"><AlertTriangle /><div><strong>Unable to load TrustProof data</strong><p>{message}</p><button onClick={retry}>Retry</button></div></div> }

function App() {
  const pathView = location.pathname === '/demo' || location.pathname === '/hadatha-demo' ? 'demo' : null
  const [view, setView] = useState<View>(pathView ?? ((location.hash.slice(1) as View) || 'overview'))
  const [dashboard, setDashboard] = useState<Dashboard | null>(null)
  const [incident, setIncident] = useState<Incident | null>(null)
  const [coverage, setCoverage] = useState<Coverage[]>([])
  const [timeline, setTimeline] = useState<TimelineEvent[]>([])
  const [graph, setGraph] = useState<GraphData>({ nodes: [], edges: [] })
  const [labState, setLabState] = useState<LabState | null>(null)
  const [assessmentHistory, setAssessmentHistory] = useState<Assessment[]>([])
  const [commercial, setCommercial] = useState<CommercialMetrics | null>(null)
  const [report, setReport] = useState<ReportData | null>(null)
  const [selectedFinding, setSelectedFinding] = useState<Finding | null>(null)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(async () => {
    setLoading(true); setError(null)
    try {
      const dash = await api<Dashboard>('/dashboard')
      setDashboard(dash)
      if (dash.latest_incident) {
        const id = dash.latest_incident.incident_id
        const [detail, cov, line, graphData, history, currentLabState] = await Promise.all([
          api<Incident>(`/incidents/${id}`), api<Coverage[]>(`/incidents/${id}/coverage`),
          api<TimelineEvent[]>(`/incidents/${id}/timeline`), api<GraphData>(`/incidents/${id}/graph`),
          api<Assessment[]>(`/incidents/${id}/assessments`),
          id === 'INC-TRUSTPROOF-LAB-001' ? api<LabState>('/lab/state') : Promise.resolve(null),
        ])
        setIncident(detail); setCoverage(cov); setTimeline(line); setGraph(graphData)
        setAssessmentHistory(history); setLabState(currentLabState)
        setSelectedFinding(detail.latest_assessment?.findings?.[0] ?? null)
        setReport(detail.latest_assessment ? await api<ReportData>(`/incidents/${id}/report`) : null)
      } else { setIncident(null); setCoverage([]); setTimeline([]); setGraph({ nodes: [], edges: [] }); setLabState(null); setAssessmentHistory([]); setReport(null) }
      setCommercial(await api<CommercialMetrics>('/commercial/metrics'))
    } catch (err) { setError(err instanceof Error ? err.message : 'Unknown error') }
    finally { setLoading(false) }
  }, [])
  useEffect(() => {
    const initialLoad = window.setTimeout(() => void load(), 0)
    return () => window.clearTimeout(initialLoad)
  }, [load])
  useEffect(() => { location.hash = view }, [view])

  const act = async (name: string, path: string) => {
    setBusy(name); setError(null)
    try { await post(path); await load() } catch (err) { setError(err instanceof Error ? err.message : 'Action failed') }
    finally { setBusy(null) }
  }
  const assessment = incident?.latest_assessment
  const nav = [
    ['demo', Presentation, 'Hadatha demo'], ['overview', LayoutDashboard, 'Assurance overview'], ['incident', Fingerprint, 'Incident detail'],
    ['evidence', Search, 'Evidence explorer'], ['coverage', Gauge, 'Coverage map'], ['report', FileCheck2, 'Closure report'], ['validation', FlaskConical, 'Commercial validation'],
  ] as const

  return <div className="app-shell">
    <aside>
      <div className="brand"><div className="brand-mark"><ShieldCheck /></div><div><strong>TrustProof</strong><small>IDENTITY CLOSURE ASSURANCE</small></div></div>
      <nav>{nav.map(([id, Icon, label]) => <button key={id} className={view === id ? 'active' : ''} onClick={() => setView(id)}><Icon size={18} />{label}</button>)}</nav>
      <div className="scope-card"><LockKeyhole size={18} /><div><strong>Observed scope</strong><span>Mock Entra / M365</span><small>Read-only verification</small></div></div>
      <div className="sidebar-foot"><CircleDot size={10} /> LOCAL SYNTHETIC LAB</div>
    </aside>
    <main>
      <header className="topbar"><div><span className="eyebrow">INDEPENDENT VERIFICATION PLANE</span><h1>{nav.find(([id]) => id === view)?.[2]}</h1></div><div className="top-actions"><span className="live"><i /> Mock connector live</span><button className="icon-btn" onClick={() => void load()} aria-label="Refresh"><RefreshCw size={17} /></button></div></header>
      {error && !loading && <div className="inline-error"><AlertTriangle size={16} /> {error}</div>}
      {loading ? <Spinner /> : error && !dashboard ? <ErrorState message={error} retry={() => void load()} /> : !incident ? (view === 'demo' ? <DemoEmptyState run={() => void act('seed', '/lab/seed')} busy={busy === 'seed'} /> : <EmptyState run={() => void act('seed', '/lab/seed')} busy={busy === 'seed'} />) : <>
        {view === 'demo' && <DemoView incident={incident} assessment={assessment} history={assessmentHistory} labState={labState} coverage={coverage} report={report} busy={busy} act={act} setView={setView} />}
        {view === 'overview' && <Overview dashboard={dashboard!} incident={incident} assessment={assessment} coverage={coverage} setView={setView} />}
        {view === 'incident' && <IncidentView incident={incident} assessment={assessment} timeline={timeline} graph={graph} busy={busy} act={act} openEvidence={(f) => { setSelectedFinding(f); setView('evidence') }} openReport={() => setView('report')} />}
        {view === 'evidence' && <EvidenceView findings={assessment?.findings ?? []} selected={selectedFinding} select={setSelectedFinding} />}
        {view === 'coverage' && <CoverageView coverage={coverage} assessment={assessment} />}
        {view === 'report' && <ReportView report={report} />}
        {view === 'validation' && <CommercialView metrics={commercial} />}
      </>}
    </main>
  </div>
}

function DemoEmptyState({ run, busy }: { run: () => void; busy: boolean }) {
  return <div className="page demo-page"><section className="demo-hero demo-intro"><div><span className="lab-label"><FlaskConical size={13} /> SYNTHETIC DEFENSIVE LAB</span><span className="eyebrow">PREPARED FOR HADATHA 2026 SUBMISSION</span><h2>Did remediation remove the authority the attacker created?</h2><p>TrustProof independently re-verifies identity authority after remediation, links the decision to evidence, and states what remains outside observation.</p></div><div className="demo-start"><strong>Competition scenario</strong><span>Four malicious identity changes</span><span>Three remediation actions succeed</span><span>One OAuth grant survives</span><button className="primary" onClick={run} disabled={busy}>{busy ? 'Loading synthetic scope…' : 'Load clean competition lab'}<ArrowRight size={16} /></button></div></section><section className="story-flow" aria-label="TrustProof competition story">{['Identity compromise', 'SOC remediation', 'Reported success', 'Independent re-check', 'Closure decision'].map((label, index) => <span key={label}><b>{label}</b>{index < 4 && <ArrowRight size={16} />}</span>)}</section><div className="demo-intro-grid"><article><AlertTriangle /><div><strong>The false-closure risk</strong><span>Password reset and session revocation do not remove an OAuth grant or application credential.</span></div></article><article><Search /><div><strong>Evidence, not workflow status</strong><span>Authoritative state and historical events determine the closure result.</span></div></article><article><Gauge /><div><strong>Qualified assurance</strong><span>The final decision exposes coverage and blind spots instead of claiming zero risk.</span></div></article></div></div>
}

function DemoView({ incident, assessment, history, labState, coverage, report, busy, act, setView }: {
  incident: Incident; assessment?: Assessment | null; history: Assessment[]; labState: LabState | null;
  coverage: Coverage[]; report: ReportData | null; busy: string | null;
  act: (name: string, path: string) => Promise<void>; setView: (view: View) => void;
}) {
  const oauth = labState?.authorities.find(item => item.authority_type === 'OAUTH_GRANT')
  const compromised = (labState?.authorities.length ?? 0) >= 4
  const remediationReported = oauth?.reported_remediation_status === 'REPORTED_SUCCESS'
  const failedRecorded = history.some(item => item.status === 'CLOSURE_FAILED')
  const oauthRemoved = oauth?.active === false
  const verified = assessment?.status === 'VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE'
  const finding = assessment?.findings.find(item => item.authority_type === 'OAUTH_GRANT')
    ?? report?.resolved_findings.find(item => item.authority_type === 'OAUTH_GRANT')
    ?? null
  const blindSpots = coverage.filter(item => item.current_state_visibility !== 'OBSERVED' || item.historical_visibility !== 'OBSERVED' || item.completeness !== 'COMPLETE')
  const stages = [
    { title: 'Clean lab loaded', detail: 'Synthetic incident scope and evidence policy', done: true },
    { title: 'Identity compromised', detail: 'Four authority changes created', done: compromised },
    { title: 'SOC remediation reported', detail: 'Three removed; OAuth reported successful', done: remediationReported },
    { title: 'TrustProof verification', detail: 'Residual OAuth forces Closure Failed', done: failedRecorded },
    { title: 'Final remediation', detail: 'OAuth grant removed from provider state', done: oauthRemoved },
    { title: 'Authoritative re-verification', detail: 'Verified only within observed scope', done: verified },
  ]
  const next = !compromised
    ? { label: 'Simulate identity compromise', name: 'demo-compromise', path: '/lab/compromise' }
    : !remediationReported
      ? { label: 'Run partial remediation', name: 'demo-partial', path: '/lab/partial-remediation' }
      : !failedRecorded
        ? { label: 'Run TrustProof verification', name: 'demo-verify-failed', path: `/incidents/${incident.incident_id}/assessments` }
        : !oauthRemoved
          ? { label: 'Remove residual OAuth grant', name: 'demo-final-remediation', path: '/lab/final-remediation' }
          : !verified
            ? { label: 'Re-run authoritative verification', name: 'demo-reverify', path: `/incidents/${incident.incident_id}/assessments` }
            : { label: 'Reset competition demo', name: 'demo-reset', path: '/lab/seed' }

  return <div className="page demo-page">
    <section className="demo-hero">
      <div><span className="lab-label"><FlaskConical size={13} /> SYNTHETIC DEFENSIVE LAB</span><span className="eyebrow">PREPARED FOR HADATHA 2026 SUBMISSION</span><h2>Containment does not automatically prove closure.</h2><p>TrustProof independently verifies whether incident-attributable residual identity authority remains after remediation.</p></div>
      <div className={`demo-decision ${tone(assessment?.status)}`}><span>Current closure decision</span><strong>{human(assessment?.status)}</strong><small>{assessment ? `${assessment.residual_authority_count} active residual path${assessment.residual_authority_count === 1 ? '' : 's'} · ${assessment.evidence_confidence} confidence` : 'Independent verification has not run'}</small></div>
    </section>

    <section className="story-flow" aria-label="TrustProof competition story">
      {['Identity compromise', 'SOC remediation', 'Reported success', 'Independent re-check', 'Closure decision'].map((label, index) => <span key={label}><b>{label}</b>{index < 4 && <ArrowRight size={16} />}</span>)}
    </section>

    <div className="demo-grid">
      <section className="panel demo-runner"><div className="panel-title row"><div><span className="eyebrow">GUIDED 3–5 MINUTE DEMO</span><h2>One incident. One remaining access path.</h2></div><span className="step-count">{stages.filter(stage => stage.done).length} / {stages.length}</span></div>
        <div className="demo-steps">{stages.map((stage, index) => <div className={stage.done ? 'done' : ''} key={stage.title}><span>{stage.done ? <CheckCircle2 /> : index + 1}</span><div><strong>{stage.title}</strong><small>{stage.detail}</small></div></div>)}</div>
        <div className="demo-actions"><button className="primary demo-next" disabled={busy !== null} onClick={() => void act(next.name, next.path)}>{busy === next.name ? 'Reading authoritative state…' : next.label}<ArrowRight size={16} /></button>{next.name !== 'demo-reset' && <button className="secondary" disabled={busy !== null} onClick={() => void act('demo-reset', '/lab/seed')}>Reset</button>}</div>
      </section>

      <section className="panel comparison"><PanelTitle eyebrow="BEFORE VS AFTER TRUSTPROOF" title="Workflow success is not closure evidence" /><div className="comparison-grid"><div><span>SOC workflow</span><strong>{remediationReported ? 'Remediation successful' : 'Awaiting remediation'}</strong><small>Password reset · Sessions revoked · Account contained</small></div><div className={oauth?.active ? 'risk' : 'resolved'}><span>Authoritative OAuth state</span><strong>{oauth ? (oauth.active ? 'Mail.ReadWrite remains active' : 'Grant confirmed removed') : 'Not yet created'}</strong><small>{oauth ? `Provider event ${oauth.source_event_id} · Re-read ${time(oauth.collected_at)}` : 'Simulate the compromise to create provider state'}</small></div><div className={assessment?.status === 'CLOSURE_FAILED' ? 'risk' : verified ? 'resolved' : ''}><span>TrustProof</span><strong>{human(assessment?.status)}</strong><small>{verified ? '0 residual authority paths within supported observed scope' : failedRecorded ? 'The incident cannot be closed while authority remains usable' : 'Assessment pending'}</small></div></div>
      </section>
    </div>

    {finding && <section className={`panel residual-spotlight ${oauthRemoved ? 'resolved' : ''}`}><div className="residual-heading"><div><span className="eyebrow">RESIDUAL AUTHORITY · {finding.residual_id}</span><h2>{human(finding.authority_type)} → {finding.target_resource}</h2></div><Badge value={oauthRemoved ? 'VERIFIED' : finding.current_state} /></div><div className="residual-facts"><KeyValue label="Origin identity" value={finding.origin_identity} /><KeyValue label="Permission" value={finding.authority_path.find(node => node.includes('.') && !node.includes('@')) ?? human(finding.authority_type)} /><KeyValue label="Remediation reported" value={human(finding.remediation_status)} /><KeyValue label="Authoritative re-check" value={oauthRemoved ? 'Confirmed removed' : 'Still active'} /><KeyValue label="Evidence confidence" value={finding.confidence} /><KeyValue label="Closure impact" value={oauthRemoved ? 'Resolved in current state' : 'Critical — Closure failed'} /></div><div className="path demo-path"><span>Authority path</span>{finding.authority_path.map((node, index) => <span key={`${node}-${index}`}><b>{node}</b>{index < finding.authority_path.length - 1 && <ChevronRight size={14} />}</span>)}</div><div className="spotlight-actions"><button className="secondary" onClick={() => setView(oauthRemoved ? 'report' : 'evidence')}>{oauthRemoved ? 'Open closure report' : 'Inspect evidence lineage'}<ChevronRight size={15} /></button><span>{finding.evidence.length} corroborating evidence objects · integrity {assessment?.evidence_integrity ?? 'verified'}</span></div></section>}

    <div className="demo-grid evidence-scope"><section className="panel"><PanelTitle eyebrow="EVIDENCE LINEAGE" title="Why TrustProof reached this decision" />{finding ? <div className="lineage-mini"><div><strong>Security conclusion</strong><span>{oauthRemoved ? 'Residual authority resolved' : 'Active OAuth authority blocks closure'}</span></div><ArrowRight /><div><strong>Authority object</strong><span>{finding.authority_id}</span></div><ArrowRight />{finding.evidence.map(item => <div key={item.evidence_id}><strong>{human(item.source_type)}</strong><span>{item.source} · {human(item.integrity_status)}</span></div>)}</div> : <p className="muted">Evidence lineage appears after TrustProof detects an incident-attributable residual path.</p>}<button className="text-btn" disabled={!finding || oauthRemoved} onClick={() => setView('evidence')}>Open full evidence view <ChevronRight size={15} /></button></section>
      <section className="panel"><PanelTitle eyebrow="COVERAGE & BLIND SPOTS" title="The decision states its limits" /><div className="scope-stats"><div><strong>{coverage.filter(item => item.completeness === 'COMPLETE').length}</strong><span>supported dimensions complete</span></div><div><strong>{blindSpots.length}</strong><span>material limitations in declared scope</span></div></div><p className="muted">Mock Entra / M365 only. External identity platforms and endpoint credential stores are not claimed as observed.</p><button className="text-btn" onClick={() => setView('coverage')}>Inspect dimension-based coverage <ChevronRight size={15} /></button></section></div>

    <section className="demo-proof"><ShieldCheck /><div><strong>What the prototype has demonstrated</strong><span>{verified && failedRecorded ? 'YES — the earlier Closure Failed assessment remains in history after verified closure.' : failedRecorded ? 'Closure Failed is recorded. Complete the final two stages to prove that the failed assessment remains in history.' : 'Run the verification stages to create an evidence-backed assessment history.'}</span></div><button className="text-btn" onClick={() => setView('incident')}>Open technical incident <ExternalLink size={15} /></button></section>
  </div>
}

function EmptyState({ run, busy }: { run: () => void; busy: boolean }) {
  return <div className="empty"><div className="empty-icon"><Database /></div><h2>No incidents</h2><p>Seed the clearly labelled TrustProof Lab Bank dataset to begin the authorized identity-closure scenario.</p><button className="primary" onClick={run} disabled={busy}>{busy ? 'Seeding…' : 'Seed clean lab'}</button></div>
}

function Overview({ dashboard, incident, assessment, coverage, setView }: { dashboard: Dashboard; incident: Incident; assessment?: Assessment | null; coverage: Coverage[]; setView: (v: View) => void }) {
  const blind = coverage.filter(c => c.completeness !== 'COMPLETE')
  return <div className="page">
    <section className={`hero-status ${tone(assessment?.status)}`}><div><span className="eyebrow">LATEST CLOSURE ASSESSMENT</span><h2>{human(assessment?.status)}</h2><p>{assessment ? assessment.status === 'CLOSURE_FAILED' ? `${assessment.residual_authority_count} incident-attributable authority path remains usable.` : 'No active residual authority was detected; the decision remains bounded by observed scope.' : 'Run an independent assessment after simulating or remediating the incident.'}</p></div><div className="assurance-seal"><ShieldCheck /><span>{assessment?.evidence_confidence ?? '—'}</span><small>Evidence confidence</small></div></section>
    <div className="metrics competition-metrics">
      <Metric label="Incidents" value={dashboard.open_incidents} icon={<Activity />} />
      <Metric label="Closure failed" value={dashboard.status_counts.CLOSURE_FAILED ?? 0} icon={<AlertTriangle />} danger={(dashboard.status_counts.CLOSURE_FAILED ?? 0) > 0} />
      <Metric label="Partially verified" value={dashboard.status_counts.PARTIALLY_VERIFIED ?? 0} icon={<Gauge />} />
      <Metric label="Closure unverified" value={dashboard.status_counts.CLOSURE_UNVERIFIED ?? 0} icon={<FileCheck2 />} />
      <Metric label="Verified closed" value={dashboard.status_counts.VERIFIED_CLOSED_WITHIN_OBSERVED_SCOPE ?? 0} icon={<CheckCircle2 />} />
      <Metric label="Active residual authority" value={dashboard.residual_authority_count} icon={<Waypoints />} danger={dashboard.residual_authority_count > 0} />
    </div>
    <div className="two-col"><section className="panel"><PanelTitle eyebrow="ACTIVE CASE" title={incident.name} /><div className="incident-row"><div><Badge value={incident.severity} /><h3>{incident.incident_id}</h3><p>{incident.description}</p></div><button className="text-btn" onClick={() => setView('incident')}>Open incident <ChevronRight size={16} /></button></div><div className="detail-grid"><KeyValue label="Affected identity" value={incident.affected_identities.join(', ')} /><KeyValue label="Confirmed compromise" value={time(incident.confirmed_compromise_time)} /><KeyValue label="Critical assets" value={incident.critical_assets.join(', ')} /><KeyValue label="Assessment time" value={time(assessment?.assessed_at)} /></div></section>
      <section className="panel"><PanelTitle eyebrow="SCOPE TRUTH" title="What could we see?" /><div className="coverage-summary"><div className="coverage-ring">{coverage.filter(c => c.completeness === 'COMPLETE').length}<small>complete</small></div><div><strong>{blind.length ? `${blind.length} material limitations` : 'Supported identity scope is complete'}</strong><p>{blind.length ? 'Blind spots qualify the closure decision.' : 'Coverage is dimension-based; no arbitrary percentage is used.'}</p></div></div><button className="secondary full" onClick={() => setView('coverage')}>Inspect coverage & blind spots</button></section></div>
  </div>
}

function Metric({ label, value, icon, danger }: { label: string; value: number; icon: React.ReactNode; danger?: boolean }) { return <div className={`metric ${danger ? 'danger' : ''}`}><div className="metric-icon">{icon}</div><div><span>{label}</span><strong>{value}</strong></div></div> }
function PanelTitle({ eyebrow, title }: { eyebrow: string; title: string }) { return <div className="panel-title"><span className="eyebrow">{eyebrow}</span><h2>{title}</h2></div> }
function KeyValue({ label, value }: { label: string; value: string }) { return <div className="key-value"><span>{label}</span><strong>{value}</strong></div> }

function IncidentView({ incident, assessment, timeline, graph, busy, act, openEvidence, openReport }: { incident: Incident; assessment?: Assessment | null; timeline: TimelineEvent[]; graph: GraphData; busy: string | null; act: (name: string, path: string) => Promise<void>; openEvidence: (f: Finding) => void; openReport: () => void }) {
  const steps = [
    ['Seed clean', '/lab/seed'], ['Simulate compromise', '/lab/compromise'], ['Partial remediation', '/lab/partial-remediation'],
    ['Run verification', `/incidents/${incident.incident_id}/assessments`], ['Final remediation', '/lab/final-remediation'], ['Re-verify', `/incidents/${incident.incident_id}/assessments`],
  ]
  return <div className="page"><section className="incident-head"><div><div className="badge-line"><Badge value={incident.severity} /><span>{incident.incident_id}</span></div><h2>{incident.name}</h2><p>{incident.description}</p></div><div className="status-box"><span>Closure decision</span><Badge value={assessment?.status ?? 'NOT_ASSESSED'} /><small>{assessment ? `Assessment ${assessment.assessment_id}` : 'Independent verification not run'}</small></div></section>
    <section className="lab-strip"><div><FlaskConical /><div><strong>Authorized technical validation lab</strong><span>Every action changes synthetic provider state; verification never trusts the workflow status.</span></div></div><div className="lab-actions">{steps.map(([name, path], index) => <button key={`${name}-${index}`} className={name.includes('verification') || name === 'Re-verify' ? 'primary small' : 'secondary small'} disabled={busy !== null} onClick={() => void act(`${name}-${index}`, path)}>{busy === `${name}-${index}` ? 'Working…' : name}</button>)}</div></section>
    <div className="two-col wide-left"><section className="panel"><PanelTitle eyebrow="COMPROMISE HORIZON" title="Evidence-aligned timeline" /><div className="timeline">{timeline.length ? timeline.map((item, i) => <div className="timeline-item" key={`${item.type}-${item.time}-${i}`}><i /><div><span>{human(item.type)}</span><strong>{item.label}</strong><small>{time(item.time)} {item.event_id ? `· ${item.event_id}` : ''}</small></div>{item.classification && <Badge value={item.classification} />}</div>) : <p className="muted">No events yet. Simulate the authorized compromise.</p>}</div></section>
      <section className="panel"><PanelTitle eyebrow="AUTHORITY GRAPH" title="Incident-attributable paths" /><AuthorityGraph graph={graph} /></section></div>
    <section className="panel"><div className="panel-title row"><div><span className="eyebrow">RESIDUAL AUTHORITY</span><h2>What still grants access?</h2></div>{assessment && <div className="count-pill">{assessment.residual_authority_count} active</div>}</div>{assessment?.findings?.length ? <div className="findings-table">{assessment.findings.map(f => <button key={f.residual_id} onClick={() => openEvidence(f)}><span className="finding-type"><AlertTriangle size={17} /><span><strong>{human(f.authority_type)}</strong><small>{f.residual_id}</small></span></span><span>{f.origin_identity}</span><span>{f.target_resource}</span><Badge value={f.current_state} /><ChevronRight size={16} /></button>)}</div> : <div className="table-empty"><CheckCircle2 /><div><strong>No active finding in the latest assessment</strong><span>{assessment ? 'The decision is still bounded by evidence integrity and coverage.' : 'Run verification to rebuild authority paths.'}</span></div></div>}</section>
    {assessment && <section className="report-callout"><FileCheck2 /><div><strong>Evidence-backed closure report</strong><span>Printable report generated from this assessment and the current database state.</span></div><button className="text-btn" onClick={openReport}>Open report <ExternalLink size={15} /></button></section>}
  </div>
}

function AuthorityGraph({ graph }: { graph: GraphData }) {
  const grouped = useMemo(() => graph.nodes.map((n, i) => ({ ...n, x: 80 + (i % 4) * 190, y: 70 + Math.floor(i / 4) * 105 })), [graph])
  const positions = new Map(grouped.map(n => [n.id, n]))
  if (!graph.nodes.length) return <div className="graph-empty"><Boxes /><p>No active authority path to render.</p><small>Paths appear after an assessment detects current residual authority.</small></div>
  return <div className="graph-wrap"><svg viewBox="0 0 700 280" role="img" aria-label="Residual authority relationship graph">{graph.edges.map((e, i) => { const a = positions.get(e.source); const b = positions.get(e.target); return a && b ? <g key={i}><line x1={a.x} y1={a.y} x2={b.x} y2={b.y} /><polyline points={`${b.x - 9},${b.y - 5} ${b.x},${b.y} ${b.x - 9},${b.y + 5}`} /></g> : null })}{grouped.map(n => <g key={n.id} className={`node ${n.kind}`}><circle cx={n.x} cy={n.y} r="24" /><text x={n.x} y={n.y + 4} textAnchor="middle">{n.kind === 'identity' ? 'ID' : n.kind === 'resource' ? 'R' : 'A'}</text><text className="node-label" x={n.x} y={n.y + 42} textAnchor="middle">{n.label.length > 24 ? `${n.label.slice(0, 22)}…` : n.label}</text></g>)}</svg></div>
}

function EvidenceView({ findings, selected, select }: { findings: Finding[]; selected: Finding | null; select: (f: Finding) => void }) {
  if (!findings.length) return <div className="empty compact"><div className="empty-icon"><Search /></div><h2>No active finding evidence</h2><p>Evidence lineage is attached to findings generated by the latest assessment. Historical assessments remain available through the API.</p></div>
  const finding = selected && findings.some(f => f.residual_id === selected.residual_id) ? selected : findings[0]
  return <div className="page evidence-layout"><section className="finding-list"><span className="eyebrow">LATEST ASSESSMENT</span><h2>Findings</h2>{findings.map(f => <button className={finding.residual_id === f.residual_id ? 'active' : ''} key={f.residual_id} onClick={() => select(f)}><span><AlertTriangle size={17} /><strong>{human(f.authority_type)}</strong></span><small>{f.residual_id} · {f.target_resource}</small></button>)}</section><section className="evidence-detail"><div className="evidence-title"><div><span className="eyebrow">EVIDENCE LINEAGE</span><h2>{finding.residual_id}</h2></div><Badge value={finding.severity} /></div><p className="explanation">{finding.explanation}</p><div className="detail-grid four"><KeyValue label="Origin identity" value={finding.origin_identity} /><KeyValue label="Actor" value={finding.actor} /><KeyValue label="Target" value={finding.target_resource} /><KeyValue label="Current state" value={human(finding.current_state)} /><KeyValue label="Remediation claim" value={human(finding.remediation_status)} /><KeyValue label="Attribution" value={finding.incident_attribution} /><KeyValue label="Confidence" value={finding.confidence} /><KeyValue label="Changed at" value={time(finding.created_or_modified_at)} /></div><div className="path"><span>Authority path</span>{finding.authority_path.map((node, i) => <span key={`${node}-${i}`}><b>{node}</b>{i < finding.authority_path.length - 1 && <ChevronRight size={14} />}</span>)}</div><h3 className="subhead">Corroborating evidence</h3><div className="evidence-chain">{finding.evidence.map(e => <article key={e.evidence_id}><div className="evidence-icon">{e.authoritative ? <Database /> : <FileCheck2 />}</div><div className="evidence-body"><div><strong>{e.source}</strong><Badge value={e.integrity_status} /></div><span>{human(e.source_type)} · {e.raw_reference}</span><div className="timestamp-trio"><small>Event time <b>{time(e.event_time)}</b></small><small>Collected at <b>{time(e.collected_at)}</b></small><small>Hash <b>{e.content_hash.slice(0, 16)}…</b></small></div></div></article>)}</div></section></div>
}

function CoverageView({ coverage, assessment }: { coverage: Coverage[]; assessment?: Assessment | null }) {
  const blind = coverage.filter(c => c.current_state_visibility !== 'OBSERVED' || c.historical_visibility !== 'OBSERVED' || c.completeness !== 'COMPLETE')
  return <div className="page"><section className="coverage-banner"><div><span className="eyebrow">DIMENSION-BASED COVERAGE</span><h2>No arbitrary coverage percentage</h2><p>Every scope claim is tied to connector capability and an actual log-window requirement.</p></div>{assessment && <div><Badge value={assessment.evidence_integrity} /><Badge value={assessment.evidence_confidence} /></div>}</section><section className="panel"><div className="coverage-table head"><span>Domain / object</span><span>Current state</span><span>Historical</span><span>Log window</span><span>Completeness</span></div>{coverage.map(c => <div className="coverage-table" key={c.coverage_id}><span><strong>{c.object_type}</strong><small>{c.domain}{c.critical ? ' · Critical' : ''}</small></span><span><Badge value={c.current_state_visibility} /></span><span><Badge value={c.historical_visibility} /></span><span>{c.log_window_days ?? '—'} / {c.required_log_window_days ?? '—'} days</span><span><Badge value={c.completeness} /></span>{c.blind_spot_reason && <p>{c.blind_spot_reason}</p>}</div>)}</section><section className="panel"><PanelTitle eyebrow="BLIND SPOTS" title={blind.length ? `${blind.length} limitations affect assurance` : 'No blind spots in supported lab scope'} />{blind.length ? blind.map(c => <div className="blind" key={c.coverage_id}><AlertTriangle /><div><strong>{c.domain} / {c.object_type}</strong><span>{c.blind_spot_reason ?? 'Visibility is incomplete for this critical scope dimension.'}</span></div></div>) : <div className="table-empty"><CheckCircle2 /><div><strong>Supported identity objects are observed</strong><span>External and legacy domains remain outside V1 unless explicitly added to incident scope.</span></div></div>}</section></div>
}

function ReportView({ report }: { report: ReportData | null }) {
  if (!report) return <div className="empty compact"><div className="empty-icon"><FileCheck2 /></div><h2>No assessment report</h2><p>Run closure verification before generating a report.</p></div>
  const { incident, assessment, coverage, resolved_findings: resolved } = report
  return <div className="page"><article className="closure-report"><header><div><span className="eyebrow">TRUSTPROOF CLOSURE ASSURANCE REPORT</span><h2>{incident.name}</h2><p>{incident.incident_id} · Assessed {time(assessment.assessed_at)}</p></div><Badge value={assessment.status} /></header><section className="report-summary"><KeyValue label="Affected identities" value={incident.affected_identities.join(', ')} /><KeyValue label="Compromise horizon" value={`${time(incident.investigation_lookback_start)} → ${time(incident.investigation_end)}`} /><KeyValue label="Evidence confidence" value={assessment.evidence_confidence} /><KeyValue label="Evidence integrity" value={assessment.evidence_integrity} /></section><section><h3>Residual authority findings</h3>{assessment.findings.length ? assessment.findings.map(f => <div className="report-finding" key={f.residual_id}><AlertTriangle /><div><strong>{human(f.authority_type)} → {f.target_resource}</strong><span>{f.explanation}</span></div><Badge value={f.current_state} /></div>) : <p className="report-none"><CheckCircle2 /> None detected in the latest assessment.</p>}</section><section><h3>Resolved findings</h3>{resolved.length ? resolved.map(f => <div className="report-finding resolved" key={f.authority_id}><CheckCircle2 /><div><strong>{human(f.authority_type)} → {f.target_resource}</strong><span>Confirmed absent from current authoritative state.</span></div></div>) : <p className="muted">None recorded.</p>}</section><section><h3>Systems verified and limits</h3><div className="report-coverage">{coverage.map(c => <div key={c.coverage_id}><span><strong>{c.object_type}</strong><small>{c.domain}</small></span><Badge value={c.current_state_visibility} /></div>)}</div></section><section className="closure-statement"><span>Qualified closure statement</span><p>{report.final_statement}</p></section><footer>This assessment makes no absolute assurance claim and is limited to the observed scope at assessment time. Use the API report endpoint with <code>?format=html</code> for a standalone PDF-ready artifact.</footer></article></div>
}

function CommercialView({ metrics }: { metrics: CommercialMetrics | null }) {
  if (!metrics) return <Spinner />
  return <div className="page"><section className="commercial-hero"><div><span className="eyebrow">PROBLEM EVIDENCE, NOT VANITY METRICS</span><h2>{human(metrics.status)}</h2><p>Synthetic and demo interviews are excluded from all real validation calculations.</p></div><div className="real-count"><strong>{metrics.real_interviews}</strong><span>REAL interviews</span><small>{metrics.excluded_demo_or_synthetic} demo/synthetic excluded</small></div></section><div className="metrics"><Metric label="Median pain score" value={metrics.pain_score_median ?? 0} icon={<Gauge />} /><Metric label="Manual process %" value={metrics.manual_process_percent ?? 0} icon={<Activity />} /><Metric label="Pilot commitments" value={metrics.pilot_commitments} icon={<FlaskConical />} /><Metric label="WTP / budget evidence" value={metrics.wtp_or_budget_evidence} icon={<Database />} /></div><section className="panel"><PanelTitle eyebrow="PREDEFINED EVIDENCE THRESHOLDS" title="What must be true before claiming validation" /><div className="thresholds">{Object.entries(metrics.thresholds).map(([key, met]) => <div key={key}><span className={met ? 'met' : 'not-met'}>{met ? <CheckCircle2 /> : <CircleDot />}</span><div><strong>{human(key)}</strong><small>{met ? 'Threshold met using REAL records only' : 'Not met'}</small></div></div>)}</div></section><section className="validation-note"><AlertTriangle /><div><strong>Commercial validation is not inferred from the technical demo.</strong><span>Only interviews labelled REAL can establish problem prevalence, buyer ownership, willingness to pay, or pilot commitment.</span></div></section></div>
}

export default App
