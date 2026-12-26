import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { ApiError } from '../services/api';
import { DrishtaraLogo } from '../components/DrishtaraLogo';

export function LoginPage() {
  const { login, t } = useApp();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await login(email, password);
      navigate('/dashboard');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Sign in failed. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ maxWidth: 460, margin: '1.5rem auto' }}>
      <div className="card card-accent">
        <div className="flex-row" style={{ marginBottom: '1rem' }}>
          <DrishtaraLogo size={36} />
          <div>
            <h1 style={{ fontSize: '1.4rem', margin: 0 }}>{t('nav_login')}</h1>
            <div className="muted">Access your private incidents, evidence & timeline</div>
          </div>
        </div>

        {error && <div className="alert alert-risk">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="login-email" className="form-label">Email address</label>
            <input
              id="login-email"
              type="email"
              className="form-input"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="login-password" className="form-label">Password</label>
            <input
              id="login-password"
              type="password"
              className="form-input"
              required
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>

          <button type="submit" className="btn btn-primary" style={{ width: '100%' }} disabled={submitting}>
            {submitting ? 'Signing in...' : t('nav_login')}
          </button>
        </form>

        <div className="alert alert-info" style={{ marginTop: '1.1rem', fontSize: '0.8rem' }}>
          <strong>Active method:</strong> Email &amp; password (Argon2id + HttpOnly session cookies). Google OAuth,
          Phone OTP, and Passkeys/WebAuthn are not yet configured in this environment.
        </div>

        <p className="muted" style={{ textAlign: 'center', marginTop: '1rem', marginBottom: 0 }}>
          Don&apos;t have an account? <Link to="/register">Create one</Link>
        </p>
      </div>
    </div>
  );
}

export function RegisterPage() {
  const { register, t } = useApp();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    if (password.length < 10) {
      setError('Password must be at least 10 characters long.');
      return;
    }
    if (password !== confirm) {
      setError('Passwords do not match.');
      return;
    }
    setSubmitting(true);
    try {
      await register(fullName, email, password);
      navigate('/dashboard');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Account creation failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ maxWidth: 460, margin: '1.5rem auto' }}>
      <div className="card card-accent">
        <div className="flex-row" style={{ marginBottom: '1rem' }}>
          <DrishtaraLogo size={36} />
          <div>
            <h1 style={{ fontSize: '1.4rem', margin: 0 }}>{t('nav_register')}</h1>
            <div className="muted">Private workspace protected by Argon2id hashing</div>
          </div>
        </div>

        {error && <div className="alert alert-risk">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="reg-name" className="form-label">Full name</label>
            <input
              id="reg-name"
              type="text"
              className="form-input"
              required
              minLength={2}
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="reg-email" className="form-label">Email address</label>
            <input
              id="reg-email"
              type="email"
              className="form-input"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="reg-password" className="form-label">Password (min 10 characters)</label>
            <input
              id="reg-password"
              type="password"
              className="form-input"
              required
              minLength={10}
              autoComplete="new-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="reg-confirm" className="form-label">Confirm password</label>
            <input
              id="reg-confirm"
              type="password"
              className="form-input"
              required
              autoComplete="new-password"
              value={confirm}
              onChange={(e) => setConfirm(e.target.value)}
            />
          </div>

          <button type="submit" className="btn btn-primary" style={{ width: '100%' }} disabled={submitting}>
            {submitting ? 'Creating account...' : t('nav_register')}
          </button>
        </form>

        <p className="muted" style={{ fontSize: '0.78rem', marginTop: '0.9rem' }}>
          Never use your banking password or share OTPs, UPI PINs, or card PINs with DRISHTARA.
        </p>

        <p className="muted" style={{ textAlign: 'center', marginTop: '0.5rem', marginBottom: 0 }}>
          Already have an account? <Link to="/login">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
