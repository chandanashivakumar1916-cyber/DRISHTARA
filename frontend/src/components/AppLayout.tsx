import React, { useState } from 'react';
import { NavLink, Link, useNavigate } from 'react-router-dom';
import {
  FiHome,
  FiGrid,
  FiMessageSquare,
  FiLink2,
  FiCheckSquare,
  FiFolder,
  FiPaperclip,
  FiClock,
  FiCompass,
  FiShield,
  FiSettings,
  FiSun,
  FiMoon,
  FiMenu,
  FiX,
  FiLogOut,
  FiLogIn,
  FiUserPlus,
} from 'react-icons/fi';
import { BRAND } from '../config/brand';
import { useApp } from '../context/AppContext';
import { LANGUAGE_LABELS, LanguageCode } from '../i18n/translations';
import { DrishtaraLogo } from './DrishtaraLogo';

export function AppLayout({ children }: { children: React.ReactNode }) {
  const { user, logout, theme, toggleTheme, language, setLanguage, t } = useApp();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const navigate = useNavigate();

  const closeSidebar = () => setSidebarOpen(false);

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  return (
    <div className="app-shell">
      <div
        className={`sidebar-backdrop ${sidebarOpen ? 'open' : ''}`}
        onClick={closeSidebar}
        aria-hidden="true"
      />

      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`} aria-label="Main navigation">
        <div className="sidebar-header">
          <DrishtaraLogo size={34} />
          <div style={{ minWidth: 0 }}>
            <div
              style={{
                fontFamily: 'var(--font-heading)',
                fontWeight: 800,
                fontSize: '1.05rem',
                letterSpacing: '0.06em',
                color: '#FFFFF0',
              }}
            >
              {BRAND.name}
            </div>
            <div style={{ fontSize: '0.72rem', color: 'rgba(255, 255, 240, 0.78)' }}>{t('tagline')}</div>
          </div>
          <button
            type="button"
            className="btn-icon mobile-menu-btn"
            style={{ marginLeft: 'auto' }}
            onClick={closeSidebar}
            aria-label="Close navigation menu"
          >
            <FiX />
          </button>
        </div>

        <nav className="sidebar-nav">
          <NavLink to="/" end className="nav-link" onClick={closeSidebar}>
            <FiHome /> {t('nav_home')}
          </NavLink>
          <NavLink to="/dashboard" className="nav-link" onClick={closeSidebar}>
            <FiGrid /> {t('nav_dashboard')}
          </NavLink>

          <div className="nav-section-label">{t('nav_section_prevent')}</div>
          <NavLink to="/message-checker" className="nav-link" onClick={closeSidebar}>
            <FiMessageSquare /> {t('nav_message_checker')}
          </NavLink>
          <NavLink to="/link-checker" className="nav-link" onClick={closeSidebar}>
            <FiLink2 /> {t('nav_link_checker')}
          </NavLink>
          <NavLink to="/verify-before-you-pay" className="nav-link" onClick={closeSidebar}>
            <FiCheckSquare /> {t('nav_verify_pay')}
          </NavLink>

          <div className="nav-section-label">{t('nav_section_investigate')}</div>
          <NavLink to="/incidents" className="nav-link" onClick={closeSidebar}>
            <FiFolder /> {t('nav_incidents')}
          </NavLink>
          <NavLink to="/evidence" className="nav-link" onClick={closeSidebar}>
            <FiPaperclip /> {t('nav_evidence')}
          </NavLink>
          <NavLink to="/timeline" className="nav-link" onClick={closeSidebar}>
            <FiClock /> {t('nav_timeline')}
          </NavLink>

          <div className="nav-section-label">{t('nav_section_respond')}</div>
          <NavLink to="/response-guide" className="nav-link" onClick={closeSidebar}>
            <FiCompass /> {t('nav_response_guide')}
          </NavLink>
          <NavLink to="/reporting-centre" className="nav-link" onClick={closeSidebar}>
            <FiShield /> {t('nav_reporting')}
          </NavLink>

          <div className="nav-section-label">{t('nav_section_account')}</div>
          <NavLink to="/settings" className="nav-link" onClick={closeSidebar}>
            <FiSettings /> {t('nav_settings')}
          </NavLink>
        </nav>

        <div className="sidebar-footer">
          <span className="badge badge-coffee" style={{ marginBottom: '0.4rem' }}>
            {BRAND.statusLabel}
          </span>
          <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.35rem' }}>
            <Link to="/privacy" onClick={closeSidebar}>
              {t('nav_privacy')}
            </Link>
            <Link to="/terms" onClick={closeSidebar}>
              {t('nav_terms')}
            </Link>
          </div>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button
              type="button"
              className="btn-icon mobile-menu-btn"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open navigation menu"
            >
              <FiMenu />
            </button>
            <span className="badge badge-neutral" title="India regional format">
              IN · INR · IST
            </span>
          </div>

          <div className="topbar-right">
            <label htmlFor="lang-select" className="sr-only">
              Select language
            </label>
            <select
              id="lang-select"
              className="form-select"
              style={{ width: 'auto', padding: '0.38rem 0.65rem', fontSize: '0.84rem' }}
              value={language}
              onChange={(e) => setLanguage(e.target.value as LanguageCode)}
            >
              {(Object.keys(LANGUAGE_LABELS) as LanguageCode[]).map((code) => (
                <option key={code} value={code}>
                  {LANGUAGE_LABELS[code]}
                </option>
              ))}
            </select>

            <button
              type="button"
              className="btn-icon"
              onClick={toggleTheme}
              aria-label={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
              title={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
            >
              {theme === 'dark' ? <FiSun /> : <FiMoon />}
            </button>

            {user ? (
              <div className="flex-row">
                <span className="muted" style={{ fontWeight: 600 }}>
                  {user.full_name}
                </span>
                <button type="button" className="btn btn-secondary" onClick={handleLogout}>
                  <FiLogOut /> {t('nav_logout')}
                </button>
              </div>
            ) : (
              <div className="flex-row">
                <Link to="/login" className="btn btn-secondary">
                  <FiLogIn /> {t('nav_login')}
                </Link>
                <Link to="/register" className="btn btn-primary">
                  <FiUserPlus /> {t('nav_register')}
                </Link>
              </div>
            )}
          </div>
        </header>

        <main className="page-content">
          {language !== 'en' && (
            <div className="alert alert-info" style={{ fontSize: '0.82rem' }}>
              {t('translation_notice')}
            </div>
          )}
          {children}
        </main>

        <footer
          style={{
            borderTop: '1px solid var(--border-subtle)',
            padding: '1rem 2rem',
            fontSize: '0.8rem',
            color: 'var(--text-muted)',
          }}
        >
          {t('footer_note')}
        </footer>
      </div>
    </div>
  );
}
