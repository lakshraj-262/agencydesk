import React, { useState } from 'react';
import { ChevronRight, CircleCheck, ShieldCheck, Sparkles } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { messageOf } from '../api/client';

const highlights = [
  'Clear project visibility for every client',
  'Client-ready collaboration and approvals',
  'Time and delivery insights in one place',
];

export default function LoginPage() {
  const { login } = useApp();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      await login(email, password);
    } catch (err) {
      setError(messageOf(err));
    } finally {
      setBusy(false);
    }
  };

  const quickFill = (value: string, secret: string) => {
    setEmail(value);
    setPassword(secret);
    setError('');
  };

  return (
    <div className="auth-wrap">
      <div className="auth-side">
        <div className="auth-orb" />
        <div className="brand inverse">
          <span className="brand-mark">A</span> AgencyDesk
        </div>
        <div className="auth-pitch">
          <div className="eyebrow light">One workspace. Every relationship.</div>
          <h1>
            Great agency work happens when everyone is <em>in sync.</em>
          </h1>
          <p>
            Projects, people, approvals and progress — connected in one calm,
            secure workspace built for agency-client delivery.
          </p>
          <ul className="auth-mini">
            {highlights.map((item) => (
              <li key={item}>
                <CircleCheck size={16} /> {item}
              </li>
            ))}
          </ul>
        </div>
        <div className="auth-preview">
          <div className="auth-preview-head">
            <span className="preview-dot" />
            <span className="preview-dot" />
            <span className="preview-dot" />
            <b>Website Redesign</b>
          </div>
          <div className="auth-preview-row">
            <span className="preview-chip">In progress</span>
            <span className="preview-chip soft">Client visible</span>
          </div>
          <div className="auth-preview-bar">
            <span style={{ width: '72%' }} />
          </div>
          <div className="auth-preview-meta">
            <span>12 of 17 tasks delivered</span>
            <b>72%</b>
          </div>
        </div>
        <div className="auth-foot">
          <Sparkles size={13} /> Built for multi-tenant agencies and their clients.
        </div>
      </div>

      <div className="auth-form-side">
        <form className="auth-form" onSubmit={submit}>
          <div className="brand mobile-brand">
            <span className="brand-mark">A</span> AgencyDesk
          </div>
          <div className="eyebrow">Welcome back</div>
          <h2>Sign in to your workspace</h2>
          <p className="muted">Enter your account details to continue.</p>

          {error && <div className="alert error">{error}</div>}

          <label>
            Email address
            <input
              type="email"
              autoComplete="username"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="you@company.com"
              required
            />
          </label>
          <label>
            Password
            <input
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Enter your password"
              required
            />
          </label>

          <button className="btn primary full" disabled={busy}>
            {busy ? 'Signing in…' : 'Sign in'} <ChevronRight size={17} />
          </button>

          <div className="secure-note">
            <ShieldCheck size={15} /> Secure, tenant-isolated access
          </div>

          <div className="demo-accounts">
            <span className="muted small">Demo accounts · password AgencyDesk#2026</span>
            <div className="demo-buttons">
              <button type="button" onClick={() => quickFill('ada@northwind.test', 'AgencyDesk#2026')}>
                Agency admin
              </button>
              <button type="button" onClick={() => quickFill('grace@northwind.test', 'AgencyDesk#2026')}>
                Team member
              </button>
              <button type="button" onClick={() => quickFill('carol@acme.test', 'AgencyDesk#2026')}>
                Client portal
              </button>
            </div>
          </div>
        </form>
        <div className="copyright">© {new Date().getFullYear()} AgencyDesk</div>
      </div>
    </div>
  );
}
