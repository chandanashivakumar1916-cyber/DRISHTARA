import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FiMessageSquare, FiLink2, FiPlus, FiShield, FiFolder, FiClock } from 'react-icons/fi';
import { useApp } from '../context/AppContext';
import { apiFetch } from '../services/api';
import { formatDateTimeIST, formatINR } from '../utils/format';

interface DashboardData {
  total_incidents: number;
  open_incidents: number;
  investigating_incidents: number;
  reported_incidents: number;
  resolved_incidents: number;
  total_evidence_items: number;
  recent_incidents: Array<{
    id: string;
    title: string;
    category: string;
    status: string;
    amount_inr: number | null;
    updated_at: string;
  }>;
  recent_events: Array<{
    id: string;
    incident_id: string;
    incident_title: string;
    title: string;
    event_time: string;
  }>;
  is_new_account: boolean;
  privacy_note: string;
}

export function DashboardPage() {
  const { user, authLoading } = useApp();
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) return;
    setLoading(true);
    apiFetch<DashboardData>('/dashboard/summary')
      .then(setData)
      .catch((err) => setError(err.message || 'Could not load dashboard.'))
      .finally(() => setLoading(false));
  }, [user]);

  if (authLoading) return <div className="card">Loading session...</div>;

  if (!user) {
    return (
      <div className="card card-accent empty-state">
        <h2>Sign in to view your private dashboard</h2>
        <p>
          For your privacy, incident counts, evidence summaries, and timeline events are available only inside an
          authenticated account. You can still use the prevention checkers as a guest.
        </p>
        <div className="flex-row" style={{ justifyContent: 'center', marginTop: '1rem' }}>
          <Link to="/login" className="btn btn-primary">Sign In</Link>
          <Link to="/register" className="btn btn-secondary">Create Account</Link>
          <Link to="/message-checker" className="btn btn-secondary">Guest Message Checker</Link>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header row-between">
        <div>
          <h1>Welcome, {user.full_name}</h1>
          <p className="page-subtitle">Your private digital safety overview (real records only).</p>
        </div>
        <Link to="/incidents" className="btn btn-primary">
          <FiPlus /> Manage Incidents
        </Link>
      </div>

      {error && <div className="alert alert-risk">{error}</div>}
      {loading && <div className="card">Loading your dashboard...</div>}

      {data && (
        <>
          <div className="grid-4" style={{ marginBottom: '1.25rem' }}>
            <div className="card">
              <div className="stat-label">Total Incidents</div>
              <div className="stat-value">{data.total_incidents}</div>
            </div>
            <div className="card">
              <div className="stat-label">Open / Investigating</div>
              <div className="stat-value">{data.open_incidents + data.investigating_incidents}</div>
            </div>
            <div className="card">
              <div className="stat-label">Reported</div>
              <div className="stat-value">{data.reported_incidents}</div>
            </div>
            <div className="card">
              <div className="stat-label">Evidence Items</div>
              <div className="stat-value">{data.total_evidence_items}</div>
            </div>
          </div>

          <div className="grid-3" style={{ marginBottom: '1.25rem' }}>
            <Link to="/message-checker" className="card" style={{ color: 'var(--text-primary)' }}>
              <FiMessageSquare className="accent-icon" style={{ fontSize: '1.25rem' }} />
              <h3 style={{ marginTop: '0.5rem' }}>Message Checker</h3>
              <p className="muted" style={{ marginBottom: 0 }}>Analyse SMS, WhatsApp, or email text privately.</p>
            </Link>
            <Link to="/link-checker" className="card" style={{ color: 'var(--text-primary)' }}>
              <FiLink2 className="accent-icon" style={{ fontSize: '1.25rem' }} />
              <h3 style={{ marginTop: '0.5rem' }}>Link Checker</h3>
              <p className="muted" style={{ marginBottom: 0 }}>Static URL inspection without opening the link.</p>
            </Link>
            <Link to="/reporting-centre" className="card" style={{ color: 'var(--text-primary)' }}>
              <FiShield className="accent-icon" style={{ fontSize: '1.25rem' }} />
              <h3 style={{ marginTop: '0.5rem' }}>Official Reporting</h3>
              <p className="muted" style={{ marginBottom: 0 }}>Helpline 1930, cybercrime.gov.in &amp; Sanchar Saathi.</p>
            </Link>
          </div>

          <div className="grid-2">
            <div className="card">
              <div className="row-between" style={{ marginBottom: '0.75rem' }}>
                <h3 style={{ margin: 0 }}><FiFolder /> Recent Incidents</h3>
                <Link to="/incidents">View all →</Link>
              </div>
              {data.recent_incidents.length === 0 ? (
                <div className="empty-state" style={{ padding: '1.25rem 0' }}>
                  <p>No incidents logged yet. Hopefully it stays that way!</p>
                  <Link to="/incidents" className="btn btn-secondary">Log an Incident</Link>
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
                  {data.recent_incidents.map((inc) => (
                    <Link
                      key={inc.id}
                      to={`/incidents/${inc.id}`}
                      style={{
                        display: 'block',
                        padding: '0.75rem',
                        borderRadius: 'var(--radius-sm)',
                        border: '1px solid var(--border-subtle)',
                        color: 'var(--text-primary)',
                      }}
                    >
                      <div className="row-between">
                        <strong>{inc.title}</strong>
                        <span className="badge badge-coffee">{inc.status}</span>
                      </div>
                      <div className="muted" style={{ marginTop: '0.2rem' }}>
                        {inc.category.replace(/_/g, ' ')} · {formatINR(inc.amount_inr)} · {formatDateTimeIST(inc.updated_at)}
                      </div>
                    </Link>
                  ))}
                </div>
              )}
            </div>

            <div className="card">
              <div className="row-between" style={{ marginBottom: '0.75rem' }}>
                <h3 style={{ margin: 0 }}><FiClock /> Recent Timeline Activity</h3>
                <Link to="/timeline">Full timeline →</Link>
              </div>
              {data.recent_events.length === 0 ? (
                <div className="empty-state" style={{ padding: '1.25rem 0' }}>
                  <p>No timeline events recorded yet.</p>
                </div>
              ) : (
                <div className="timeline">
                  {data.recent_events.map((ev) => (
                    <div key={ev.id} className="timeline-item">
                      <span className="timeline-dot" />
                      <div><strong>{ev.title}</strong></div>
                      <div className="muted">
                        <Link to={`/incidents/${ev.incident_id}`}>{ev.incident_title}</Link> · {formatDateTimeIST(ev.event_time)}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          <p className="muted" style={{ marginTop: '1rem', fontSize: '0.8rem' }}>
            {data.privacy_note}
          </p>
        </>
      )}
    </div>
  );
}
