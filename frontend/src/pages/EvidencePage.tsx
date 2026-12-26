import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FiPaperclip, FiDownload } from 'react-icons/fi';
import { useApp } from '../context/AppContext';
import { apiFetch } from '../services/api';
import { BRAND } from '../config/brand';
import { formatDateTimeIST } from '../utils/format';

interface EvidenceItem {
  id: string;
  incident_id: string;
  evidence_type: string;
  original_filename: string;
  file_size_bytes: number;
  reference_value: string | null;
  scan_status: string;
  created_at: string;
}

export function EvidencePage() {
  const { user, authLoading, t } = useApp();
  const [items, setItems] = useState<EvidenceItem[]>([]);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) return;
    apiFetch<EvidenceItem[]>('/evidence')
      .then(setItems)
      .catch((err) => setError(err.message || 'Unable to load evidence.'));
  }, [user]);

  if (authLoading) return <div className="card">Loading...</div>;
  if (!user) {
    return (
      <div className="card card-accent empty-state">
        <h2>Private Evidence Organiser</h2>
        <p>Sign in to view and manage screenshots, documents, and transaction references linked to your incidents.</p>
        <Link to="/login" className="btn btn-primary">Sign In</Link>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1><FiPaperclip /> {t('nav_evidence')}</h1>
        <p className="page-subtitle">Private evidence vault across your incidents. Files are never sent to external services without your consent.</p>
      </div>

      {error && <div className="alert alert-risk">{error}</div>}

      {items.length === 0 ? (
        <div className="card empty-state">
          <h3>No evidence uploaded yet</h3>
          <p>Open any incident inside the Incident Manager to attach screenshots, PDFs, or UTR references.</p>
          <Link to="/incidents" className="btn btn-secondary">Go to Incident Manager</Link>
        </div>
      ) : (
        <div className="card">
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {items.map((ev) => (
              <div
                key={ev.id}
                style={{
                  padding: '0.85rem',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: 'var(--radius-sm)',
                }}
              >
                <div className="row-between">
                  <div>
                    <strong>{ev.original_filename}</strong>
                    <div className="muted" style={{ fontSize: '0.8rem' }}>
                      {ev.evidence_type.replace(/_/g, ' ')} · {formatDateTimeIST(ev.created_at)}
                      {ev.reference_value ? ` · Ref: ${ev.reference_value}` : ` · ${ev.file_size_bytes} bytes`}
                    </div>
                  </div>
                  <div className="flex-row">
                    <Link to={`/incidents/${ev.incident_id}`} className="btn btn-secondary">View Incident</Link>
                    {!ev.reference_value && (
                      <a href={`${BRAND.apiBaseUrl}/evidence/${ev.id}/download`} className="btn btn-primary">
                        <FiDownload /> Download
                      </a>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
