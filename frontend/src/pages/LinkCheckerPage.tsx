import React, { useState } from 'react';
import { FiLink2, FiAlertTriangle, FiInfo, FiCheckCircle } from 'react-icons/fi';
import { apiFetch, ApiError } from '../services/api';
import { useApp } from '../context/AppContext';

interface LinkResult {
  normalized_input: string;
  scheme: string | null;
  hostname: string | null;
  assessment_label: 'no_obvious_warning_signs' | 'needs_verification' | 'suspicious_patterns_detected';
  display_label: string;
  summary: string;
  disclaimer: string;
  indicators: Array<{
    code: string;
    title: string;
    severity: 'low' | 'medium' | 'high';
    explanation: string;
    matched_hint?: string | null;
  }>;
  recommended_precautions: string[];
  reputation_status: { provider_configured: boolean; mode: string; note: string };
  fetched_remotely: boolean;
}

export function LinkCheckerPage() {
  const { t } = useApp();
  const [url, setUrl] = useState('');
  const [result, setResult] = useState<LinkResult | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setResult(null);
    setLoading(true);
    try {
      const data = await apiFetch<LinkResult>('/check/link', {
        method: 'POST',
        body: JSON.stringify({ url }),
      });
      setResult(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to inspect link.');
    } finally {
      setLoading(false);
    }
  };

  const alertClass =
    result?.assessment_label === 'suspicious_patterns_detected'
      ? 'alert-risk'
      : result?.assessment_label === 'needs_verification'
        ? 'alert-warn'
        : 'alert-safe';

  return (
    <div>
      <div className="page-header">
        <h1><FiLink2 /> {t('nav_link_checker')}</h1>
        <p className="page-subtitle">
          Static URL structure inspection. DRISHTARA <strong>never opens, fetches, or downloads from</strong> any
          submitted link.
        </p>
      </div>

      <div className="card card-accent" style={{ marginBottom: '1.25rem' }}>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="url-input" className="form-label">URL to inspect</label>
            <input
              id="url-input"
              type="text"
              className="form-input"
              placeholder="e.g. https://example.com/verify"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              required
            />
          </div>

          {error && <div className="alert alert-risk">{error}</div>}

          <div className="flex-row">
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Inspecting...' : t('btn_check_link')}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setUrl('http://paytm-kyc-update.xyz/login.apk')}
            >
              Try Demo Suspicious URL
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => {
                setUrl('');
                setResult(null);
                setError('');
              }}
            >
              {t('btn_clear')}
            </button>
          </div>
        </form>
      </div>

      {result && (
        <div className="card">
          <div className={`alert ${alertClass}`}>
            <div className="row-between">
              <strong style={{ fontSize: '1.05rem', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                {result.assessment_label === 'suspicious_patterns_detected' && <FiAlertTriangle />}
                {result.assessment_label === 'needs_verification' && <FiInfo />}
                {result.assessment_label === 'no_obvious_warning_signs' && <FiCheckCircle />}
                {result.display_label}
              </strong>
              <span className="badge badge-neutral">
                {result.fetched_remotely ? 'Remote lookup' : 'Static only · Never opened'}
              </span>
            </div>
            <p style={{ marginTop: '0.45rem', marginBottom: 0 }}>{result.summary}</p>
          </div>

          <div className="grid-2" style={{ marginBottom: '1rem' }}>
            <div className="card" style={{ padding: '0.85rem' }}>
              <div className="stat-label">Parsed Hostname</div>
              <div style={{ fontWeight: 600, wordBreak: 'break-all' }}>{result.hostname || '—'}</div>
            </div>
            <div className="card" style={{ padding: '0.85rem' }}>
              <div className="stat-label">Reputation API Status</div>
              <div style={{ fontSize: '0.88rem' }}>{result.reputation_status.note}</div>
            </div>
          </div>

          <h3>Indicators ({result.indicators.length})</h3>
          {result.indicators.length === 0 ? (
            <p className="muted">No structural red flags detected by local rules. Still verify unfamiliar links.</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem', marginBottom: '1rem' }}>
              {result.indicators.map((ind) => (
                <div
                  key={ind.code}
                  style={{
                    padding: '0.85rem',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--border-subtle)',
                    background: 'var(--bg-surface-elevated)',
                  }}
                >
                  <div className="row-between">
                    <strong>{ind.title}</strong>
                    <span
                      className={`badge ${
                        ind.severity === 'high' ? 'badge-risk' : ind.severity === 'medium' ? 'badge-warn' : 'badge-info'
                      }`}
                    >
                      {ind.severity.toUpperCase()}
                    </span>
                  </div>
                  <p className="muted" style={{ marginTop: '0.35rem', marginBottom: 0 }}>{ind.explanation}</p>
                </div>
              ))}
            </div>
          )}

          <h4>Recommended precautions</h4>
          <ul className="muted">
            {result.recommended_precautions.map((p) => (
              <li key={p}>{p}</li>
            ))}
          </ul>

          <div className="alert alert-info" style={{ marginBottom: 0, fontSize: '0.82rem' }}>
            {result.disclaimer}
          </div>
        </div>
      )}
    </div>
  );
}
