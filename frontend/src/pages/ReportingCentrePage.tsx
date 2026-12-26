import { useEffect, useState } from 'react';
import { FiShield, FiExternalLink, FiPhoneCall } from 'react-icons/fi';
import { apiFetch } from '../services/api';
import { useApp } from '../context/AppContext';

interface Resource {
  id: string;
  name: string;
  url: string;
  phone: string | null;
  category: string;
  best_for: string;
  notes: string;
}

export function ReportingCentrePage() {
  const { t } = useApp();
  const [resources, setResources] = useState<Resource[]>([]);
  const [disclaimer, setDisclaimer] = useState('');

  useEffect(() => {
    apiFetch<{ resources: Resource[]; disclaimer: string }>('/guidance/reporting-centre')
      .then((res) => {
        setResources(res.resources);
        setDisclaimer(res.disclaimer);
      })
      .catch(() => undefined);
  }, []);

  return (
    <div>
      <div className="page-header">
        <h1><FiShield /> {t('nav_reporting')}</h1>
        <p className="page-subtitle">
          Official Indian cybercrime and suspicious-communication reporting channels.
        </p>
      </div>

      <div className="alert alert-warn">
        <strong>Distinction matters:</strong> For <strong>financial cyber fraud loss</strong> in India, contact your
        bank immediately and use helpline <strong>1930</strong> or <strong>cybercrime.gov.in</strong>. For{' '}
        <strong>suspicious calls, SMS, or WhatsApp messages</strong> (including when no money was lost), use{' '}
        <strong>Sanchar Saathi / CHAKSHU</strong>.
      </div>

      <div className="grid-3" style={{ marginBottom: '1.25rem' }}>
        {resources.map((r) => (
          <div key={r.id} className="card card-accent" style={{ display: 'flex', flexDirection: 'column' }}>
            <span className="badge badge-coffee" style={{ alignSelf: 'flex-start', marginBottom: '0.6rem' }}>
              {r.category.replace(/_/g, ' ')}
            </span>
            <h3>{r.name}</h3>
            {r.phone && (
              <div className="highlight-text" style={{ fontSize: '1.65rem', fontWeight: 800, margin: '0.25rem 0' }}>
                <FiPhoneCall style={{ verticalAlign: 'middle', marginRight: '0.35rem' }} />
                {r.phone}
              </div>
            )}
            <p className="muted" style={{ flex: 1 }}>{r.best_for}</p>
            <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>{r.notes}</p>
            <a
              href={r.url}
              target="_blank"
              rel="noopener noreferrer"
              className="btn btn-primary"
              style={{ marginTop: '0.75rem' }}
            >
              Visit Official Portal <FiExternalLink />
            </a>
          </div>
        ))}
      </div>

      <div className="alert alert-info" style={{ marginBottom: 0 }}>
        <strong>Important Notice:</strong> {disclaimer}
      </div>
    </div>
  );
}
