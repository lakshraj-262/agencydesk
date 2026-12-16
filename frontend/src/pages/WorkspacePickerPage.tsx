import { Building2, ChevronRight } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { roleLabel } from '../lib/format';

export default function WorkspacePickerPage() {
  const { workspaces, choose, user, logout } = useApp();

  return (
    <div className="center-page">
      <div className="workspace-picker">
        <div className="brand">
          <span className="brand-mark">A</span> AgencyDesk
        </div>
        <div className="eyebrow">Workspace selector</div>
        <h1>Where would you like to work?</h1>
        <p className="muted">
          Your account is linked to more than one workspace, each with its own
          access level.
        </p>
        <div className="workspace-list">
          {workspaces.length ? (
            workspaces.map((workspace) => (
              <button
                key={workspace.key}
                className="workspace-option"
                onClick={() => choose(workspace)}
              >
                <span className="workspace-icon">
                  <Building2 size={18} />
                </span>
                <span className="workspace-copy">
                  <b>{workspace.client_name || workspace.agency_name}</b>
                  <small>
                    {workspace.agency_name} · {roleLabel(workspace.role)}
                  </small>
                </span>
                <ChevronRight size={17} />
              </button>
            ))
          ) : (
            <p className="muted small">
              You don&rsquo;t have access to any workspace yet. Ask an agency admin to
              invite you, then sign in again.
            </p>
          )}
        </div>
        <div className="picker-foot">
          <span>{user?.email}</span>
          <button className="text-btn" onClick={() => logout()}>
            Sign out
          </button>
        </div>
      </div>
    </div>
  );
}
