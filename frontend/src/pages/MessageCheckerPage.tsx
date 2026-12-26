import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FiMessageSquare, FiAlertTriangle, FiInfo, FiCheckCircle } from 'react-icons/fi';
import { apiFetch, ApiError } from '../services/api';
import { useApp } from '../context/AppContext';

interface Indicator {
  code: string;
  title: string;
  severity: 'low' | 'medium' | 'high';
  explanation: string;
  matched_hint?: string | null;
}

interface MessageResult {
  assessment_label: 'no_obvious_warning_signs' | 'needs_verification' | 'suspicious_patterns_detected';
  display_label: string;
  summary: string;
  disclaimer: string;
  indicators: Indicator[];
  extracted_urls_checked: Array<{ url: string; display_label: string; indicator_count: number }>;
  recommended_precautions: string[];
  suggested_next_steps: string[];
  privacy_note: string;
}

const SAMPLE_SCAM =
  'URGENT: Your bank KYC is suspended today. Share your OTP immediately or click http://sbi-kyc-verify.xyz/login to prevent account block.';

export function MessageCheckerPage() {
  const { t } = useApp();
  const [channel, setChannel] = useState('sms');
  const [messageText, setMessageText] = useState('');
  const [result, setResult] = useState<MessageResult | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setResult(null);
    if (messageText.trim().length < 3) {
      setError('Please paste a message of at least 3 characters.');
      return;
    }
    setLoading(true);
    try {
      const data = await apiFetch<MessageResult>('/check/message', {
        method: 'POST',
        body: JSON.stringify({ message_text: messageText, channel }),
      });
      setResult(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to analyse message right now.');
    } finally {
      setLoading(false);
    }
  };

  const badgeClass =
    result?.assessment_label === 'suspicious_patterns_detected'
      ? 'alert-risk'
      : result?.assessment_label === 'needs_verification'
        ? 'alert-warn'
        : 'alert-safe';

  return (
    <div>
      <div className="page-header">
        <h1><FiMessageSquare /> {t('nav_message_checker')}</h1>
        <p className="page-subtitle">
          Paste a suspicious SMS, WhatsApp message, email, or social media text to inspect warning signs. Submitted
          message content is processed in memory and is <strong>not saved</strong> by default.
        </p>
      </div>

      <div className="card card-accent" style={{ marginBottom: '1.25rem' }}>
        <form onSubmit={handleSubmit}>
          <div className="grid-2">
            <div className="form-group">
              <label htmlFor="msg-channel" className="form-label">Message source</label>
              <select
                id="msg-channel"
                className="form-select"
                value={channel}
                onChange={(e) => setChannel(e.target.value)}
              >
                <option value="sms">SMS</option>
                <option value="whatsapp">WhatsApp</option>
                <option value="email">Email</option>
                <option value="social_media">Social Media</option>
                <option value="other">Other</option>
              </select>
            </div>
            <div className="form-group" style={{ justifyContent: 'flex-end' }}>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setMessageText(SAMPLE_SCAM)}
              >
                Try Clearly Labelled Demo Sample
              </button>
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="msg-text" className="form-label">Message text to inspect</label>
            <textarea
              id="msg-text"
              className="form-textarea"
              placeholder="Paste the suspicious message here (do NOT include your real OTPs, passwords, or PINs)..."
              value={messageText}
              onChange={(e) => setMessageText(e.target.value)}
              required
            />
          </div>

          {error && <div className="alert alert-risk">{error}</div>}

          <div className="flex-row">
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Analysing...' : t('btn_check_message')}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => {
                setMessageText('');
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
          <div className={`alert ${badgeClass}`}>
            <div className="row-between">
              <strong style={{ fontSize: '1.05rem', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                {result.assessment_label === 'suspicious_patterns_detected' && <FiAlertTriangle />}
                {result.assessment_label === 'needs_verification' && <FiInfo />}
                {result.assessment_label === 'no_obvious_warning_signs' && <FiCheckCircle />}
                {result.display_label}
              </strong>
              <span className="badge badge-neutral">Local Rules Only</span>
            </div>
            <p style={{ marginTop: '0.45rem', marginBottom: 0 }}>{result.summary}</p>
          </div>

          <h3>Detected warning signs ({result.indicators.length})</h3>
          {result.indicators.length === 0 ? (
            <p className="muted">No rule-based warning signs triggered, but always stay cautious with unexpected requests.</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.7rem', marginBottom: '1rem' }}>
              {result.indicators.map((ind) => (
                <div
                  key={ind.code + (ind.matched_hint || '')}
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
                  <p className="muted" style={{ marginTop: '0.35rem', marginBottom: ind.matched_hint ? '0.25rem' : 0 }}>
                    {ind.explanation}
                  </p>
                  {ind.matched_hint && (
                    <div style={{ fontSize: '0.78rem' }} className="highlight-text">
                      Trigger cue: <code>{ind.matched_hint}</code>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          {result.extracted_urls_checked.length > 0 && (
            <div style={{ marginBottom: '1rem' }}>
              <h4>Embedded links inspected statically (not opened)</h4>
              {result.extracted_urls_checked.map((u) => (
                <div key={u.url} className="muted" style={{ marginBottom: '0.3rem' }}>
                  <code>{u.url}</code> — <strong>{u.display_label}</strong> ({u.indicator_count} indicator(s))
                </div>
              ))}
            </div>
          )}

          <div className="grid-2">
            <div>
              <h4>Recommended precautions</h4>
              <ul className="muted">
                {result.recommended_precautions.map((p) => (
                  <li key={p}>{p}</li>
                ))}
              </ul>
            </div>
            <div>
              <h4>Suggested next steps</h4>
              <ul className="muted">
                {result.suggested_next_steps.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ul>
            </div>
          </div>

          <div className="alert alert-info" style={{ marginTop: '0.75rem', marginBottom: 0, fontSize: '0.82rem' }}>
            <div><strong>Privacy:</strong> {result.privacy_note}</div>
            <div style={{ marginTop: '0.3rem' }}><strong>Important:</strong> {result.disclaimer}</div>
          </div>

          <div className="flex-row" style={{ marginTop: '1rem' }}>
            <Link to="/response-guide" className="btn btn-secondary">What Should I Do Next?</Link>
            <Link to="/reporting-centre" className="btn btn-primary">Official Reporting Centre</Link>
          </div>
        </div>
      )}
    </div>
  );
}
