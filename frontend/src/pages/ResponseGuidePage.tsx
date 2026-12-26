import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FiCompass, FiShield } from 'react-icons/fi';
import { apiFetch } from '../services/api';
import { useApp } from '../context/AppContext';

interface ResponseGuide {
  id: string;
  title: string;
  urgency: string;
  summary: string;
  immediate_steps: string[];
  do_not_do: string[];
}

export function ResponseGuidePage() {
  const { t } = useApp();
  const [guides, setGuides] = useState<ResponseGuide[]>([]);
  const [disclaimer, setDisclaimer] = useState('');
  const [selectedId, setSelectedId] = useState('financial_fraud');

  useEffect(() => {
    apiFetch<{ guides: ResponseGuide[]; disclaimer: string }>('/guidance/response-guides')
      .then((res) => {
        setGuides(res.guides);
        setDisclaimer(res.disclaimer);
        if (res.guides.length > 0) setSelectedId(res.guides[0].id);
      })
      .catch(() => undefined);
  }, []);

  const active = guides.find((g) => g.id === selectedId);

  return (
    <div>
      <div className="page-header">
        <h1><FiCompass /> {t('nav_response_guide')}</h1>
        <p className="page-subtitle">Practical step-by-step response guidance tailored to your situation.</p>
      </div>

      <div className="flex-row" style={{ marginBottom: '1.25rem' }}>
        {guides.map((g) => (
          <button
            key={g.id}
            type="button"
            className={`btn ${g.id === selectedId ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setSelectedId(g.id)}
          >
            {g.title}
          </button>
        ))}
      </div>

      {active && (
        <div className="card card-accent">
          <div className="row-between">
            <h2>{active.title}</h2>
            <span className={`badge ${active.urgency === 'high' ? 'badge-risk' : 'badge-warn'}`}>
              {active.urgency === 'high' ? 'High Urgency' : 'Act Promptly'}
            </span>
          </div>
          <p className="muted">{active.summary}</p>

          <h3>Immediate Steps</h3>
          <ol style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem', paddingLeft: '1.35rem' }}>
            {active.immediate_steps.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>

          <h3 style={{ marginTop: '1.25rem' }}>What NOT To Do</h3>
          <ul style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem', paddingLeft: '1.35rem' }}>
            {active.do_not_do.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>

          <div className="flex-row" style={{ marginTop: '1.25rem' }}>
            <Link to="/reporting-centre" className="btn btn-primary"><FiShield /> Official Reporting Centre</Link>
            <Link to="/incidents" className="btn btn-secondary">Log Private Incident</Link>
          </div>

          <div className="alert alert-info" style={{ marginTop: '1.25rem', marginBottom: 0, fontSize: '0.82rem' }}>
            {disclaimer}
          </div>
        </div>
      )}
    </div>
  );
}
