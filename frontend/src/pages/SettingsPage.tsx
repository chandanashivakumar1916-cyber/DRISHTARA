import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FiSettings, FiTrash2 } from 'react-icons/fi';
import { useApp } from '../context/AppContext';
import { LANGUAGE_LABELS, LanguageCode } from '../i18n/translations';
import { apiFetch, ApiError } from '../services/api';

export function SettingsPage() {
  const {
    user,
    refreshAuth,
    theme,
    toggleTheme,
    language,
    setLanguage,
    textSize,
    setTextSize,
    contrastMode,
    setContrastMode,
    t,
  } = useApp();
  const navigate = useNavigate();
  const [error, setError] = useState('');
  const [deleting, setDeleting] = useState(false);

  const handleDeleteAccount = async () => {
    if (!window.confirm('Permanently delete your DRISHTARA account, all private incidents, timelines, and evidence files? This cannot be undone.')) {
      return;
    }
    setError('');
    setDeleting(true);
    try {
      await apiFetch('/auth/me', { method: 'DELETE' });
      await refreshAuth();
      navigate('/');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to delete account.');
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1><FiSettings /> {t('nav_settings')}</h1>
        <p className="page-subtitle">Personalise appearance, language, accessibility, and privacy controls.</p>
      </div>

      {error && <div className="alert alert-risk">{error}</div>}

      <div className="grid-2">
        <div className="card">
          <h3>Appearance &amp; Language</h3>
          <div className="form-group">
            <label htmlFor="pref-theme" className="form-label">Colour theme</label>
            <button id="pref-theme" type="button" className="btn btn-secondary" onClick={toggleTheme}>
              Current: {theme === 'dark' ? 'Dark Mode' : 'Light Mode'} (Click to switch)
            </button>
          </div>
          <div className="form-group">
            <label htmlFor="pref-lang" className="form-label">Interface language</label>
            <select
              id="pref-lang"
              className="form-select"
              value={language}
              onChange={(e) => setLanguage(e.target.value as LanguageCode)}
            >
              {(Object.keys(LANGUAGE_LABELS) as LanguageCode[]).map((code) => (
                <option key={code} value={code}>{LANGUAGE_LABELS[code]}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="card">
          <h3>Accessibility</h3>
          <div className="form-group">
            <label htmlFor="pref-text" className="form-label">Text size</label>
            <select
              id="pref-text"
              className="form-select"
              value={textSize}
              onChange={(e) => setTextSize(e.target.value as 'normal' | 'large' | 'xlarge')}
            >
              <option value="normal">Standard</option>
              <option value="large">Large</option>
              <option value="xlarge">Extra Large</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="pref-contrast" className="form-label">Contrast mode</label>
            <select
              id="pref-contrast"
              className="form-select"
              value={contrastMode}
              onChange={(e) => setContrastMode(e.target.value as 'normal' | 'high')}
            >
              <option value="normal">Standard Contrast</option>
              <option value="high">High Contrast</option>
            </select>
          </div>
          <p className="muted" style={{ fontSize: '0.82rem', marginBottom: 0 }}>
            System reduced-motion preferences (<code>prefers-reduced-motion</code>) are respected automatically.
          </p>
        </div>
      </div>

      {user && (
        <div className="card" style={{ marginTop: '1.25rem', borderColor: 'var(--color-burgundy)' }}>
          <h3>Data Control &amp; Account Deletion</h3>
          <p className="muted">
            Signed in as <strong>{user.email}</strong> (role: <code>{user.role}</code>). You may permanently delete your
            account and all associated private incidents, timeline entries, and uploaded evidence files stored by this
            application. Note: in production deployments with encrypted backups, removed items expire according to the
            backup retention cycle.
          </p>
          <button type="button" className="btn btn-danger" onClick={handleDeleteAccount} disabled={deleting}>
            <FiTrash2 /> {deleting ? 'Deleting...' : 'Delete My Account & Data'}
          </button>
        </div>
      )}
    </div>
  );
}
