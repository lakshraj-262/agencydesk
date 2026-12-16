import React, { useEffect, useRef, useState } from 'react';
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import {
  Building2,
  Check,
  ChevronDown,
  CheckCircle2,
  FolderKanban,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  Sun,
  Users,
  X,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { useTheme } from '../context/ThemeContext';
import { Avatar } from './ui';
import { cx, roleLabel } from '../lib/format';

interface NavItem {
  to: string;
  label: string;
  icon: React.ElementType;
}

export default function AppShell() {
  const { user, workspace, workspaces, choose, logout } = useApp();
  const { dark, toggle } = useTheme();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [collapsed, setCollapsed] = useState(false);
  const [switchOpen, setSwitchOpen] = useState(false);
  const switchRef = useRef<HTMLDivElement>(null);

  const isAdmin = workspace?.role === 'agency_admin';
  const isClient = workspace?.role === 'client_user';

  const items: NavItem[] = [
    { to: '/', label: 'Overview', icon: LayoutDashboard },
    { to: '/projects', label: 'Projects', icon: FolderKanban },
    { to: '/tasks', label: 'Tasks', icon: CheckCircle2 },
    ...(isAdmin
      ? [
          { to: '/clients', label: 'Clients', icon: Building2 },
          { to: '/team', label: 'Team & access', icon: Users },
        ]
      : []),
  ];

  const title =
    items.find((item) => item.to === location.pathname)?.label ??
    (location.pathname.startsWith('/projects/') ? 'Project workspace' : 'Workspace');

  useEffect(() => {
    setMobileOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    const onClick = (event: MouseEvent) => {
      if (switchRef.current && !switchRef.current.contains(event.target as Node)) {
        setSwitchOpen(false);
      }
    };
    document.addEventListener('mousedown', onClick);
    return () => document.removeEventListener('mousedown', onClick);
  }, []);

  return (
    <div className={cx('app-shell', collapsed && 'is-collapsed')}>
      <aside className={cx('sidebar', mobileOpen && 'mobile-open')}>
        <div className="side-brand">
          <span className="brand-mark">A</span>
          {!collapsed && <span>AgencyDesk</span>}
          <button className="icon-btn side-close" onClick={() => setMobileOpen(false)}>
            <X size={18} />
          </button>
        </div>

        <div className="workspace-switch" ref={switchRef}>
          <button
            className="workspace-switch-btn"
            onClick={() => workspaces.length > 1 && setSwitchOpen((value) => !value)}
            title={workspaces.length > 1 ? 'Switch workspace' : undefined}
          >
            <span className="workspace-icon small">
              <Building2 size={16} />
            </span>
            {!collapsed && (
              <>
                <span className="switch-copy">
                  <b>{workspace?.client_name || workspace?.agency_name}</b>
                  <small>{roleLabel(workspace?.role || '')}</small>
                </span>
                {workspaces.length > 1 && <ChevronDown size={15} />}
              </>
            )}
          </button>
          {switchOpen && !collapsed && (
            <div className="workspace-menu">
              {workspaces.map((item) => (
                <button
                  key={item.key}
                  className={cx('workspace-menu-item', item.key === workspace?.key && 'active')}
                  onClick={() => {
                    choose(item);
                    setSwitchOpen(false);
                    navigate('/');
                  }}
                >
                  <span className="workspace-menu-copy">
                    <b>{item.client_name || item.agency_name}</b>
                    <small>
                      {item.agency_name} · {roleLabel(item.role)}
                    </small>
                  </span>
                  {item.key === workspace?.key && <Check size={15} />}
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="nav-label">Workspace</div>
        <nav className="side-nav">
          {items.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) => cx('nav-link', isActive && 'active')}
              title={collapsed ? item.label : undefined}
            >
              <item.icon size={18} />
              {!collapsed && <span>{item.label}</span>}
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="nav-label">Preferences</div>
          <button className="nav-link" onClick={toggle}>
            {dark ? <Sun size={18} /> : <Moon size={18} />}
            {!collapsed && <span>{dark ? 'Light appearance' : 'Dark appearance'}</span>}
          </button>
          <button
            className="nav-link"
            onClick={() => setCollapsed((value) => !value)}
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {collapsed ? <PanelLeftOpen size={18} /> : <PanelLeftClose size={18} />}
            {!collapsed && <span>Collapse sidebar</span>}
          </button>
          <div className="side-profile">
            <Avatar name={user?.name} />
            {!collapsed && (
              <div className="profile-copy">
                <b>{user?.name}</b>
                <small>{user?.email}</small>
              </div>
            )}
            <button className="icon-btn" onClick={() => logout()} title="Sign out">
              <LogOut size={17} />
            </button>
          </div>
        </div>
      </aside>

      {mobileOpen && <div className="mobile-scrim" onClick={() => setMobileOpen(false)} />}

      <main className="main-area">
        <header className="topbar">
          <button className="icon-btn mobile-menu" onClick={() => setMobileOpen(true)}>
            <Menu size={20} />
          </button>
          <div className="crumb">
            <span>Workspace</span>
            <span className="crumb-sep">/</span>
            <b>{title}</b>
          </div>
          <div className="top-actions">
            {isClient && <span className="view-badge">Client view</span>}
            <span className="top-date">
              {new Intl.DateTimeFormat('en', {
                weekday: 'short',
                month: 'short',
                day: 'numeric',
              }).format(new Date())}
            </span>
            <div className="top-divider" />
            <div className="top-user">
              <span className="top-user-copy">
                <b>{user?.name}</b>
                <small>{roleLabel(workspace?.role || '')}</small>
              </span>
              <Avatar name={user?.name} size="md" />
            </div>
          </div>
        </header>
        <div className="page-wrap">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
