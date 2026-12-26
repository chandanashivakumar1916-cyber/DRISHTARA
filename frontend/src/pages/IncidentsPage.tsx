import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FiFolder, FiPlus } from 'react-icons/fi';
import { useApp } from '../context/AppContext';
import { apiFetch, ApiError } from '../services/api';
import { formatDateTimeIST, formatINR } from '../utils/format';

interface IncidentSummary {
  id: string;
  title: string;
  category: string;
  platform: string | null;
  amount_inr: number | null;
  status: string;
  acknowledgement_ref: string | null;
  updated_at: string;
  evidence_count: number;
  events_count: number;
}

const CATEGORIES = [
  ['financial_fraud', 'Financial Fraud'],
  ['upi_payment_scam', 'UPI / Payment Scam'],
  ['online_shopping_fraud', 'Online Shopping Fraud'],
  ['fake_job_offer', 'Fake Job Offer'],
  ['impersonation', 'Impersonation'],
  ['phishing', 'Phishing'],
  ['investment_scam', 'Investment Scam'],
  ['account_takeover', 'Account Takeover'],
  ['other', 'Other'],
];

export function IncidentsPage() {
  const { user, authLoading, t } = useApp();
  const navigate = useNavigate();
  const [incidents, setIncidents] = useState<IncidentSummary[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const [title, setTitle] = useState('');
  const [category, setCategory] = useState('upi_payment_scam');
  const [platform, setPlatform] = useState('');
  const [description, setDescription] = useState('');
  const [amountInr, setAmountInr] = useState('');
  const [actionsTaken, setActionsTaken] = useState('');
  const [saving, setSaving] = useState(false);

  const loadIncidents = async () => {
    setLoading(true);
    try {
      const list = await apiFetch<IncidentSummary[]>('/incidents');
      setIncidents(list);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load incidents.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (user) loadIncidents();
  }, [user]);

  if (authLoading) return <div className="card">Loading...</div>;
  if (!user) {
    return (
      <div className="card card-accent empty-state">
        <h2>Private Incident Manager</h2>
        <p>Sign in or create an account to privately record and manage digital fraud incidents.</p>
        <div className="flex-row" style={{ justifyContent: 'center' }}>
          <Link to="/login" className="btn btn-primary">Sign In</Link>
          <Link to="/register" className="btn btn-secondary">Create Account</Link>
        </div>
      </div>
    );
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSaving(true);
    try {
      const created = await apiFetch<{ id: string }>('/incidents', {
        method: 'POST',
        body: JSON.stringify({
          title,
          category,
          platform: platform || null,
          description,
          amount_inr: amountInr ? Number(amountInr) : null,
          actions_taken: actionsTaken || null,
        }),
      });
      navigate(`/incidents/${created.id}`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not create incident.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <div className="page-header row-between">
        <div>
          <h1><FiFolder /> {t('nav_incidents')}</h1>
          <p className="page-subtitle">All incidents are private to your account and enforced on the backend.</p>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => setShowForm((s) => !s)}>
          <FiPlus /> {showForm ? 'Cancel' : t('btn_create_incident')}
        </button>
      </div>

      {error && <div className="alert alert-risk">{error}</div>}

      {showForm && (
        <div className="card card-accent" style={{ marginBottom: '1.25rem' }}>
          <h2>Log New Fraud Incident</h2>
          <form onSubmit={handleCreate}>
            <div className="grid-2">
              <div className="form-group">
                <label htmlFor="inc-title" className="form-label">Incident title</label>
                <input
                  id="inc-title"
                  className="form-input"
                  required
                  minLength={3}
                  placeholder="e.g. Fake courier SMS payment request"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                />
              </div>
              <div className="form-group">
                <label htmlFor="inc-cat" className="form-label">Category</label>
                <select
                  id="inc-cat"
                  className="form-select"
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                >
                  {CATEGORIES.map(([val, label]) => (
                    <option key={val} value={val}>{label}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="grid-2">
              <div className="form-group">
                <label htmlFor="inc-platform" className="form-label">Platform / service involved (optional)</label>
                <input
                  id="inc-platform"
                  className="form-input"
                  placeholder="e.g. WhatsApp, PhonePe, Instagram"
                  value={platform}
                  onChange={(e) => setPlatform(e.target.value)}
                />
              </div>
              <div className="form-group">
                <label htmlFor="inc-amount" className="form-label">Amount involved in INR (optional)</label>
                <input
                  id="inc-amount"
                  type="number"
                  min="0"
                  step="0.01"
                  className="form-input"
                  placeholder="e.g. 2500"
                  value={amountInr}
                  onChange={(e) => setAmountInr(e.target.value)}
                />
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="inc-desc" className="form-label">Incident description</label>
              <textarea
                id="inc-desc"
                className="form-textarea"
                required
                minLength={5}
                placeholder="Describe what happened. Do NOT store OTPs, UPI PINs, or banking passwords here."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
            </div>

            <div className="form-group">
              <label htmlFor="inc-actions" className="form-label">Actions already taken (optional)</label>
              <input
                id="inc-actions"
                className="form-input"
                placeholder="e.g. Called bank helpline, blocked sender"
                value={actionsTaken}
                onChange={(e) => setActionsTaken(e.target.value)}
              />
            </div>

            <button type="submit" className="btn btn-primary" disabled={saving}>
              {saving ? 'Saving...' : t('btn_save')}
            </button>
          </form>
        </div>
      )}

      {loading ? (
        <div className="card">Loading your incidents...</div>
      ) : incidents.length === 0 ? (
        <div className="card empty-state">
          <h3>No private incidents yet</h3>
          <p>Use the button above whenever you need to document and track a suspicious incident or fraud event.</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
          {incidents.map((inc) => (
            <Link
              key={inc.id}
              to={`/incidents/${inc.id}`}
              className="card"
              style={{ color: 'var(--text-primary)', display: 'block' }}
            >
              <div className="row-between">
                <div>
                  <h3 style={{ marginBottom: '0.2rem' }}>{inc.title}</h3>
                  <div className="muted">
                    {inc.category.replace(/_/g, ' ')}
                    {inc.platform ? ` · ${inc.platform}` : ''}
                    {inc.amount_inr !== null ? ` · ${formatINR(inc.amount_inr)}` : ''}
                  </div>
                </div>
                <div className="flex-row">
                  <span className="badge badge-brand">{inc.status}</span>
                  <span className="badge badge-neutral">{inc.evidence_count} evidence</span>
                  <span className="badge badge-neutral">{inc.events_count} events</span>
                </div>
              </div>
              <div className="muted" style={{ fontSize: '0.78rem', marginTop: '0.5rem' }}>
                Updated {formatDateTimeIST(inc.updated_at)}
                {inc.acknowledgement_ref ? ` · Ack: ${inc.acknowledgement_ref}` : ''}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
