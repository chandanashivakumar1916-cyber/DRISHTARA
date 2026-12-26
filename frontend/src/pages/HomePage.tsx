import { Link } from 'react-router-dom';
import { FiMessageSquare, FiLink2, FiShield, FiFolder, FiCheckSquare, FiCompass } from 'react-icons/fi';
import { useApp } from '../context/AppContext';
import { BRAND } from '../config/brand';

export function HomePage() {
  const { user, t } = useApp();

  return (
    <div>
      <section className="hero">
        <span className="badge badge-coffee" style={{ marginBottom: '0.85rem' }}>
          {BRAND.name} · {BRAND.statusLabel}
        </span>
        <h1 style={{ fontSize: '2.15rem', marginBottom: '0.75rem', color: '#FFFFF0' }}>
          {t('hero_title')}
        </h1>
        <p style={{ fontSize: '1.02rem', marginBottom: '1.5rem' }}>{t('hero_desc')}</p>
        <div className="flex-row">
          <Link to="/message-checker" className="btn btn-primary">
            <FiMessageSquare /> {t('cta_check_message')}
          </Link>
          <Link to="/link-checker" className="btn btn-secondary">
            <FiLink2 /> {t('cta_check_link')}
          </Link>
          <Link to="/reporting-centre" className="btn btn-secondary">
            <FiShield /> {t('cta_reporting')}
          </Link>
        </div>
      </section>

      <section className="grid-3" style={{ marginBottom: '1.5rem' }}>
        <div className="card card-accent">
          <span className="badge badge-brand">{t('stage_prevent')}</span>
          <h3 style={{ marginTop: '0.6rem' }}>Identify warning signs early</h3>
          <p className="muted">{t('stage_prevent_desc')}</p>
          <div className="flex-row" style={{ marginTop: '0.75rem' }}>
            <Link to="/message-checker">Message Checker →</Link>
            <Link to="/link-checker">Link Checker →</Link>
          </div>
        </div>

        <div className="card">
          <span className="badge badge-coffee">{t('stage_investigate')}</span>
          <h3 style={{ marginTop: '0.6rem' }}>Organise incidents privately</h3>
          <p className="muted">{t('stage_investigate_desc')}</p>
          <div className="flex-row" style={{ marginTop: '0.75rem' }}>
            <Link to={user ? '/incidents' : '/login'}>
              {user ? 'Open Incident Manager →' : 'Sign in to track incidents →'}
            </Link>
          </div>
        </div>

        <div className="card">
          <span className="badge badge-safe">{t('stage_respond')}</span>
          <h3 style={{ marginTop: '0.6rem' }}>Act with clear guidance</h3>
          <p className="muted">{t('stage_respond_desc')}</p>
          <div className="flex-row" style={{ marginTop: '0.75rem' }}>
            <Link to="/response-guide">What Should I Do Next? →</Link>
            <Link to="/reporting-centre">Reporting Centre →</Link>
          </div>
        </div>
      </section>

      <section className="grid-2">
        <div className="card">
          <div className="row-between" style={{ marginBottom: '0.5rem' }}>
            <h3>Verify Before You Pay</h3>
            <FiCheckSquare className="accent-icon" />
          </div>
          <p className="muted">
            Guided verification checklists for job offers, online shopping, investment schemes, business opportunities,
            UPI payment requests, and tech support calls.
          </p>
          <Link to="/verify-before-you-pay" className="btn btn-secondary" style={{ marginTop: '0.5rem' }}>
            Open Checklists
          </Link>
        </div>

        <div className="card">
          <div className="row-between" style={{ marginBottom: '0.5rem' }}>
            <h3>Feature Roadmap Transparency</h3>
            <FiCompass className="accent-icon" />
          </div>
          <p className="muted">
            DRISHTARA never fabricates data. The <strong>Phone Number Checker</strong> is intentionally deferred until a
            reliable, lawful reputation provider is configured. Cyber Safety Academy, Family Safety Mode, Notifications,
            and Admin Dashboard are planned for later phases.
          </p>
        </div>
      </section>

      {!user && (
        <section className="card" style={{ marginTop: '1.25rem' }}>
          <div className="row-between">
            <div>
              <h3>Need private incident & evidence tracking?</h3>
              <p className="muted" style={{ marginBottom: 0 }}>
                Guest mode lets you use the Message Checker, Link Checker, Verify Before You Pay, Response Guides, and
                Reporting Centre without signing up. Create a free account to save private incidents, evidence, and
                timelines.
              </p>
            </div>
            <Link to="/register" className="btn btn-primary">
              <FiFolder /> Create Private Account
            </Link>
          </div>
        </section>
      )}
    </div>
  );
}
