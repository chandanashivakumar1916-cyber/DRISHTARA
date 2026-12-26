import React, { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { FiArrowLeft, FiDownload, FiTrash2, FiUpload, FiPlus } from 'react-icons/fi';
import { apiFetch, ApiError } from '../services/api';
import { useApp } from '../context/AppContext';
import { BRAND } from '../config/brand';
import { formatDateTimeIST, formatINR } from '../utils/format';

interface IncidentDetail {
  id: string;
  title: string;
  category: string;
  platform: string | null;
  description: string;
  amount_inr: number | null;
  status: string;
  actions_taken: string | null;
  recommended_next_steps: string | null;
  acknowledgement_ref: string | null;
  created_at: string;
  updated_at: string;
  events: Array<{
    id: string;
    event_type: string;
    title: string;
    details: string | null;
    event_time: string;
    is_auto_generated: boolean;
  }>;
  evidence_files: Array<{
    id: string;
    evidence_type: string;
    original_filename: string;
    content_type: string;
    file_size_bytes: number;
    reference_value: string | null;
    scan_status: string;
    created_at: string;
  }>;
}

export function IncidentDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user, authLoading } = useApp();
  const [incident, setIncident] = useState<IncidentDetail | null>(null);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [loading, setLoading] = useState(true);

  const [status, setStatus] = useState('open');
  const [ackRef, setAckRef] = useState('');

  const [eventTitle, setEventTitle] = useState('');
  const [eventDetails, setEventDetails] = useState('');

  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [evidenceType, setEvidenceType] = useState('screenshot');

  const [refTitle, setRefTitle] = useState('');
  const [refType, setRefType] = useState('transaction_ref');
  const [refValue, setRefValue] = useState('');

  const load = useCallback(async () => {
    if (!id) return;
    setLoading(true);
    try {
      const data = await apiFetch<IncidentDetail>(`/incidents/${id}`);
      setIncident(data);
      setStatus(data.status);
      setAckRef(data.acknowledgement_ref || '');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Incident not found or access denied.');
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    if (authLoading) return;
    if (!user) {
      navigate('/login', { replace: true });
      return;
    }
    load();
  }, [authLoading, user, load, navigate]);

  const handleUpdateStatus = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id) return;
    setError('');
    setNotice('');
    try {
      await apiFetch(`/incidents/${id}`, {
        method: 'PATCH',
        body: JSON.stringify({ status, acknowledgement_ref: ackRef || null }),
      });
      setNotice('Incident updated.');
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Update failed.');
    }
  };

  const handleDeleteIncident = async () => {
    if (!id || !window.confirm('Permanently delete this incident and all linked evidence?')) return;
    try {
      await apiFetch(`/incidents/${id}`, { method: 'DELETE' });
      navigate('/incidents');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not delete incident.');
    }
  };

  const handleAddEvent = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id) return;
    try {
      await apiFetch(`/incidents/${id}/events`, {
        method: 'POST',
        body: JSON.stringify({ event_type: 'note', title: eventTitle, details: eventDetails || null }),
      });
      setEventTitle('');
      setEventDetails('');
      setNotice('Timeline event added.');
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not add timeline event.');
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id || !uploadFile) return;
    setError('');
    const form = new FormData();
    form.append('file', uploadFile);
    form.append('evidence_type', evidenceType);
    try {
      await apiFetch(`/incidents/${id}/evidence/upload`, { method: 'POST', body: form });
      setUploadFile(null);
      setNotice('Evidence uploaded securely.');
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'File upload rejected.');
    }
  };

  const handleAddRef = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id) return;
    try {
      await apiFetch(`/incidents/${id}/evidence/note`, {
        method: 'POST',
        body: JSON.stringify({ evidence_type: refType, title: refTitle, reference_value: refValue }),
      });
      setRefTitle('');
      setRefValue('');
      setNotice('Evidence reference saved.');
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not save reference.');
    }
  };

  const handleDeleteEvidence = async (evidenceId: string) => {
    if (!window.confirm('Delete this evidence item permanently?')) return;
    try {
      await apiFetch(`/evidence/${evidenceId}`, { method: 'DELETE' });
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not delete evidence.');
    }
  };

  if (loading) return <div className="card">Loading incident...</div>;
  if (!incident) {
    return (
      <div className="card">
        <div className="alert alert-risk">{error || 'Incident not found.'}</div>
        <Link to="/incidents" className="btn btn-secondary"><FiArrowLeft /> Back to Incidents</Link>
      </div>
    );
  }

  return (
    <div>
      <div className="row-between" style={{ marginBottom: '1rem' }}>
        <Link to="/incidents" className="btn btn-secondary"><FiArrowLeft /> Back</Link>
        <button type="button" className="btn btn-danger" onClick={handleDeleteIncident}>
          <FiTrash2 /> Delete Incident
        </button>
      </div>

      {error && <div className="alert alert-risk">{error}</div>}
      {notice && <div className="alert alert-safe">{notice}</div>}

      <div className="card card-accent" style={{ marginBottom: '1.25rem' }}>
        <div className="row-between">
          <div>
            <h1 style={{ marginBottom: '0.25rem' }}>{incident.title}</h1>
            <div className="muted">
              {incident.category.replace(/_/g, ' ')}
              {incident.platform ? ` · ${incident.platform}` : ''}
              {incident.amount_inr !== null ? ` · ${formatINR(incident.amount_inr)}` : ''}
            </div>
          </div>
          <span className="badge badge-brand">{incident.status.toUpperCase()}</span>
        </div>
        <p style={{ marginTop: '0.85rem', whiteSpace: 'pre-wrap' }}>{incident.description}</p>
        {incident.actions_taken && (
          <div className="muted"><strong>Actions taken:</strong> {incident.actions_taken}</div>
        )}

        <form onSubmit={handleUpdateStatus} className="grid-3" style={{ marginTop: '1.1rem', alignItems: 'end' }}>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label htmlFor="upd-status" className="form-label">Status</label>
            <select id="upd-status" className="form-select" value={status} onChange={(e) => setStatus(e.target.value)}>
              <option value="open">Open</option>
              <option value="investigating">Investigating</option>
              <option value="reported">Reported</option>
              <option value="resolved">Resolved</option>
              <option value="archived">Archived</option>
            </select>
          </div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label htmlFor="upd-ack" className="form-label">Official Acknowledgement Ref</label>
            <input
              id="upd-ack"
              className="form-input"
              placeholder="e.g. cybercrime.gov.in ack number"
              value={ackRef}
              onChange={(e) => setAckRef(e.target.value)}
            />
          </div>
          <button type="submit" className="btn btn-primary">Update Status</button>
        </form>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Private Evidence ({incident.evidence_files.length})</h3>
          <div className="alert alert-info" style={{ fontSize: '0.8rem' }}>
            Allowed files: PNG, JPG, WEBP, PDF, TXT, CSV (max 10 MB). Local dev mode marks files as{' '}
            <code>unchecked_local_dev</code> until an external malware scanner is connected.
          </div>

          <form onSubmit={handleUpload} style={{ marginBottom: '1rem' }}>
            <div className="form-group">
              <label htmlFor="ev-type" className="form-label">Evidence type</label>
              <select
                id="ev-type"
                className="form-select"
                value={evidenceType}
                onChange={(e) => setEvidenceType(e.target.value)}
              >
                <option value="screenshot">Screenshot</option>
                <option value="image">Image</option>
                <option value="pdf_document">PDF Document</option>
                <option value="text_message">Text Record</option>
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="ev-file" className="form-label">Upload file</label>
              <input
                id="ev-file"
                type="file"
                className="form-input"
                onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
              />
            </div>
            <button type="submit" className="btn btn-primary" disabled={!uploadFile}>
              <FiUpload /> Upload Evidence
            </button>
          </form>

          <form onSubmit={handleAddRef} style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '1rem', marginBottom: '1rem' }}>
            <h4>Add Non-File Reference (UTR, URL, Ack #)</h4>
            <div className="form-group">
              <label htmlFor="ref-type" className="form-label">Reference type</label>
              <select id="ref-type" className="form-select" value={refType} onChange={(e) => setRefType(e.target.value)}>
                <option value="transaction_ref">Transaction / UTR Reference</option>
                <option value="website_url">Website URL</option>
                <option value="email_record">Email Record</option>
                <option value="communication_history">Communication History</option>
                <option value="acknowledgement_info">Complaint Acknowledgement</option>
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="ref-title" className="form-label">Label</label>
              <input id="ref-title" className="form-input" required value={refTitle} onChange={(e) => setRefTitle(e.target.value)} />
            </div>
            <div className="form-group">
              <label htmlFor="ref-val" className="form-label">Value</label>
              <input id="ref-val" className="form-input" required value={refValue} onChange={(e) => setRefValue(e.target.value)} />
            </div>
            <button type="submit" className="btn btn-secondary"><FiPlus /> Save Reference</button>
          </form>

          {incident.evidence_files.length === 0 ? (
            <p className="muted">No evidence attached yet.</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              {incident.evidence_files.map((ev) => (
                <div
                  key={ev.id}
                  style={{
                    padding: '0.75rem',
                    border: '1px solid var(--border-subtle)',
                    borderRadius: 'var(--radius-sm)',
                  }}
                >
                  <div className="row-between">
                    <strong>{ev.original_filename}</strong>
                    <div className="flex-row">
                      {!ev.reference_value && (
                        <a
                          href={`${BRAND.apiBaseUrl}/evidence/${ev.id}/download`}
                          className="btn-icon"
                          aria-label={`Download ${ev.original_filename}`}
                        >
                          <FiDownload />
                        </a>
                      )}
                      <button
                        type="button"
                        className="btn-icon"
                        onClick={() => handleDeleteEvidence(ev.id)}
                        aria-label={`Delete ${ev.original_filename}`}
                      >
                        <FiTrash2 />
                      </button>
                    </div>
                  </div>
                  <div className="muted" style={{ fontSize: '0.78rem' }}>
                    {ev.evidence_type.replace(/_/g, ' ')} · {ev.reference_value ? `Ref: ${ev.reference_value}` : `${ev.file_size_bytes} bytes · ${ev.scan_status}`}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card">
          <h3>Fraud Timeline ({incident.events.length})</h3>
          <form onSubmit={handleAddEvent} style={{ marginBottom: '1.25rem' }}>
            <div className="form-group">
              <label htmlFor="evn-title" className="form-label">Add event title</label>
              <input
                id="evn-title"
                className="form-input"
                required
                placeholder="e.g. Reported transaction to bank helpline"
                value={eventTitle}
                onChange={(e) => setEventTitle(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="evn-details" className="form-label">Details (optional)</label>
              <input
                id="evn-details"
                className="form-input"
                value={eventDetails}
                onChange={(e) => setEventDetails(e.target.value)}
              />
            </div>
            <button type="submit" className="btn btn-secondary"><FiPlus /> Add Timeline Entry</button>
          </form>

          <div className="timeline">
            {incident.events.map((ev) => (
              <div key={ev.id} className="timeline-item">
                <span className="timeline-dot" />
                <div className="row-between">
                  <strong>{ev.title}</strong>
                  {ev.is_auto_generated && <span className="badge badge-neutral">Auto</span>}
                </div>
                {ev.details && <div className="muted">{ev.details}</div>}
                <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                  {formatDateTimeIST(ev.event_time)}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
