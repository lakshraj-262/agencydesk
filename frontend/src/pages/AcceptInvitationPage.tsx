import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { CircleCheck } from 'lucide-react';
import { api, messageOf } from '../api/client';

export default function AcceptInvitationPage() {
  const navigate = useNavigate();
  const [token, setToken] = useState('');
  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [done, setDone] = useState(false);
  const [busy, setBusy] = useState(false);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      await api.post('/invitations/accept', { token, name, password });
      setDone(true);
    } catch (err) {
      setError(messageOf(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="center-page">
      <form className="panel invite-form" onSubmit={submit}>
        <div className="brand">
          <span className="brand-mark">A</span> AgencyDesk
        </div>
        {done ? (
          <>
            <div className="invite-success-icon">
              <CircleCheck size={26} />
            </div>
            <h2>You&rsquo;re in</h2>
            <p className="muted">
              Your invitation was accepted and your account is ready. You can now
              sign in with your new password.
            </p>
            <button
              type="button"
              className="btn primary full"
              onClick={() => navigate('/login')}
            >
              Go to sign in
            </button>
          </>
        ) : (
          <>
            <h2>Join your workspace</h2>
            <p className="muted">
              Create your account using the invitation token you received.
            </p>
            {error && <div className="alert error">{error}</div>}
            <label>
              Invitation token
              <input
                value={token}
                onChange={(event) => setToken(event.target.value)}
                required
              />
            </label>
            <label>
              Your name
              <input
                value={name}
                onChange={(event) => setName(event.target.value)}
                required
              />
            </label>
            <label>
              Create password
              <input
                type="password"
                minLength={8}
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
              />
            </label>
            <button className="btn primary full" disabled={busy}>
              {busy ? 'Accepting…' : 'Accept invitation'}
            </button>
            <button
              type="button"
              className="text-btn invite-back"
              onClick={() => navigate('/login')}
            >
              Back to sign in
            </button>
          </>
        )}
      </form>
    </div>
  );
}
