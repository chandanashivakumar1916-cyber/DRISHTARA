import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FiClock } from 'react-icons/fi';
import { useApp } from '../context/AppContext';
import { apiFetch } from '../services/api';
import { formatDateTimeIST } from '../utils/format';

interface TimelineEntry {
  id: string;
  incident_id: string;
  incident_title: string;
  incident_status: string;
  event_type: string;
  title: string;
  details: string | null;
  event_time: string;
  is_auto_generated: boolean;
}

export function TimelinePage() {
  const { user, authLoading, t } = useApp();
  const [events, setEvents] = useState<TimelineEntry[]>([]);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) return;
    apiFetch<TimelineEntry[]>('/timeline')
      .then(setEvents)
      .catch((err) => setError(err.message || 'Could not load timeline.'));
  }, [user]);

  if (authLoading) return <div className="card">Loading...</div>;
  if (!user) {
    return (
      <div className="card card-accent empty-state">
        <h2>Fraud Timeline</h2>
        <p>Sign in to view your chronological incident and action history.</p>
        <Link to="/login" className="btn btn-primary">Sign In</Link>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1><FiClock /> {t('nav_timeline')}</h1>
        <p className="page-subtitle">Chronological history across all of your private incidents (IST).</p>
      </div>

      {error && <div className="alert alert-risk">{error}</div>}

      {events.length === 0 ? (
        <div className="card empty-state">
          <h3>No timeline events recorded</h3>
          <p>Events appear automatically when you create incidents, change status, or attach evidence.</p>
        </div>
      ) : (
        <div className="card">
          <div className="timeline">
            {events.map((ev) => (
              <div key={ev.id} className="timeline-item">
                <span className="timeline-dot" />
                <div className="row-between">
                  <strong>{ev.title}</strong>
                  <span className="badge badge-neutral">{ev.is_auto_generated ? 'Auto' : 'Manual'}</span>
                </div>
                {ev.details && <div className="muted">{ev.details}</div>}
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>
                  <Link to={`/incidents/${ev.incident_id}`}>{ev.incident_title}</Link> · {formatDateTimeIST(ev.event_time)}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
