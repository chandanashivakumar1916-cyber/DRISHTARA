import { useEffect, useState } from 'react';
import { FiCheckSquare, FiAlertCircle } from 'react-icons/fi';
import { apiFetch } from '../services/api';
import { useApp } from '../context/AppContext';

interface Scenario {
  id: string;
  title: string;
  summary: string;
  red_flags: string[];
  checklist: string[];
  verification_questions: string[];
}

export function VerifyBeforePayPage() {
  const { t } = useApp();
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [disclaimer, setDisclaimer] = useState('');
  const [activeId, setActiveId] = useState<string>('job_offer');
  const [checked, setChecked] = useState<Record<string, boolean>>({});
  const [error, setError] = useState('');

  useEffect(() => {
    apiFetch<{ scenarios: Scenario[]; disclaimer: string }>('/guidance/verify-before-you-pay')
      .then((res) => {
        setScenarios(res.scenarios);
        setDisclaimer(res.disclaimer);
        if (res.scenarios.length > 0) setActiveId(res.scenarios[0].id);
      })
      .catch((err) => setError(err.message || 'Could not load verification checklists.'));
  }, []);

  const active = scenarios.find((s) => s.id === activeId);
  const toggleItem = (key: string) => setChecked((prev) => ({ ...prev, [key]: !prev[key] }));

  return (
    <div>
      <div className="page-header">
        <h1><FiCheckSquare /> {t('nav_verify_pay')}</h1>
        <p className="page-subtitle">
          Interactive verification checklists to help you pause and verify before paying or sharing sensitive details.
        </p>
      </div>

      {error && <div className="alert alert-risk">{error}</div>}

      <div className="flex-row" style={{ marginBottom: '1.25rem' }}>
        {scenarios.map((sc) => (
          <button
            key={sc.id}
            type="button"
            className={`btn ${sc.id === activeId ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setActiveId(sc.id)}
          >
            {sc.title}
          </button>
        ))}
      </div>

      {active && (
        <div className="grid-2">
          <div className="card card-accent">
            <h2>{active.title}</h2>
            <p className="muted">{active.summary}</p>

            <h3 style={{ marginTop: '1rem' }}>Verification Checklist</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              {active.checklist.map((item, idx) => {
                const key = `${active.id}_chk_${idx}`;
                return (
                  <label
                    key={key}
                    style={{
                      display: 'flex',
                      alignItems: 'flex-start',
                      gap: '0.6rem',
                      cursor: 'pointer',
                      padding: '0.55rem',
                      borderRadius: 'var(--radius-sm)',
                      background: 'var(--bg-surface-elevated)',
                    }}
                  >
                    <input
                      type="checkbox"
                      checked={!!checked[key]}
                      onChange={() => toggleItem(key)}
                      style={{ marginTop: '0.2rem' }}
                    />
                    <span>{item}</span>
                  </label>
                );
              })}
            </div>

            <h3 style={{ marginTop: '1.25rem' }}>Questions to Ask Yourself</h3>
            <ul className="muted">
              {active.verification_questions.map((q) => (
                <li key={q}>{q}</li>
              ))}
            </ul>
          </div>

          <div className="card">
            <h3><FiAlertCircle className="accent-icon" /> Common Warning Signs</h3>
            <ul style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem', paddingLeft: '1.2rem' }}>
              {active.red_flags.map((rf) => (
                <li key={rf}>{rf}</li>
              ))}
            </ul>
            <div className="alert alert-warn" style={{ marginTop: '1.25rem', marginBottom: 0 }}>
              <strong>Important:</strong> {disclaimer}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
