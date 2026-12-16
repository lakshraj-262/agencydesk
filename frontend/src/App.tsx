import type { ReactNode } from 'react';
import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { useApp } from './context/AppContext';
import AppShell from './components/AppShell';
import LoginPage from './pages/LoginPage';
import AcceptInvitationPage from './pages/AcceptInvitationPage';
import WorkspacePickerPage from './pages/WorkspacePickerPage';
import DashboardPage from './pages/DashboardPage';
import ProjectsPage from './pages/ProjectsPage';
import ProjectDetailPage from './pages/ProjectDetailPage';
import TasksPage from './pages/TasksPage';
import ClientsPage from './pages/ClientsPage';
import TeamPage from './pages/TeamPage';

function FullScreenLoader() {
  return (
    <div className="loading-screen">
      <div className="brand-mark">A</div>
      <span>Preparing your workspace…</span>
    </div>
  );
}

export default function App() {
  const { user, workspace, workspaces, loading } = useApp();
  const location = useLocation();

  if (loading) return <FullScreenLoader />;

  const needsWorkspaceChoice = !!user && !workspace;

  return (
    <Routes>
      <Route
        path="/login"
        element={user ? <Navigate to="/" replace /> : <LoginPage />}
      />
      <Route path="/accept-invitation" element={<AcceptInvitationPage />} />
      <Route
        path="/*"
        element={
          !user ? (
            <Navigate to="/login" state={{ from: location }} replace />
          ) : needsWorkspaceChoice ? (
            <WorkspacePickerPage />
          ) : (
            <AppShell />
          )
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="projects" element={<ProjectsPage />} />
        <Route path="projects/:projectId" element={<ProjectDetailPage />} />
        <Route path="tasks" element={<TasksPage />} />
        <Route path="clients" element={<AdminOnly><ClientsPage /></AdminOnly>} />
        <Route path="team" element={<AdminOnly><TeamPage /></AdminOnly>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}

function AdminOnly({ children }: { children: ReactNode }) {
  const { workspace } = useApp();
  if (workspace?.role !== 'agency_admin') return <Navigate to="/" replace />;
  return <>{children}</>;
}
