import React from 'react';
import { AlertCircle, Inbox, Lock, Users, X } from 'lucide-react';
import { messageOf } from '../api/client';
import {
  cx,
  initials,
  statusLabel,
} from '../lib/format';
import type { TaskPriority, TaskStatus, Visibility } from '../types';

export function PageHeading({
  eyebrow,
  title,
  description,
  action,
}: {
  eyebrow?: string;
  title: React.ReactNode;
  description?: React.ReactNode;
  action?: React.ReactNode;
}) {
  return (
    <div className="page-heading">
      <div className="page-heading-copy">
        {eyebrow && <div className="eyebrow">{eyebrow}</div>}
        <h1>{title}</h1>
        {description && <p className="muted">{description}</p>}
      </div>
      {action && <div className="page-heading-action">{action}</div>}
    </div>
  );
}

export function Stat({
  label,
  value,
  sub,
  icon: Icon,
  accent = 'blue',
}: {
  label: string;
  value: React.ReactNode;
  sub: string;
  icon: React.ElementType;
  accent?: 'blue' | 'amber' | 'violet' | 'green';
}) {
  return (
    <div className={cx('stat-card', `accent-${accent}`)}>
      <div className="stat-top">
        <span>{label}</span>
        <span className={cx('stat-icon', accent)}>
          <Icon size={18} />
        </span>
      </div>
      <div className="stat-value">{value}</div>
      <div className="stat-sub">{sub}</div>
    </div>
  );
}

export function Avatar({
  name,
  size = 'md',
}: {
  name?: string | null;
  size?: 'sm' | 'md' | 'lg';
}) {
  return (
    <span className={cx('avatar', `avatar-${size}`)} aria-hidden>
      {initials(name)}
    </span>
  );
}

export function Chip({
  children,
  icon: Icon,
  tone,
}: {
  children: React.ReactNode;
  icon?: React.ElementType;
  tone?: 'soft' | 'brand' | 'green' | 'amber' | 'violet' | 'danger';
}) {
  return (
    <span className={cx('chip', tone)}>
      {Icon && <Icon size={12} />}
      {children}
    </span>
  );
}

export function PriorityTag({ priority }: { priority: TaskPriority }) {
  return <span className={cx('priority', priority)}>{priority}</span>;
}

export function VisibilityTag({
  visibility,
  compact = false,
}: {
  visibility: Visibility;
  compact?: boolean;
}) {
  if (visibility === 'client_visible') {
    return (
      <span className="visibility-tag shared" title="Visible to the client">
        <Users size={11} /> {compact ? 'Client' : 'Client visible'}
      </span>
    );
  }
  return (
    <span className="visibility-tag internal" title="Internal only — never shown to clients">
      <Lock size={11} /> {compact ? 'Internal' : 'Internal only'}
    </span>
  );
}

export function StatusPill({ status }: { status: TaskStatus }) {
  return <span className={cx('status-pill', status)}>{statusLabel(status)}</span>;
}

export function ApprovalPill({ status }: { status: string }) {
  const tone =
    status === 'approved' ? 'approved' : status === 'needs_changes' ? 'changes' : 'pending';
  const label =
    status === 'approved'
      ? 'Approved'
      : status === 'needs_changes'
        ? 'Needs changes'
        : 'Awaiting review';
  return <span className={cx('approval-pill', tone)}>{label}</span>;
}

export function ErrorPanel({ error }: { error: unknown }) {
  return (
    <div className="alert error">
      <AlertCircle size={16} />
      <span>{messageOf(error)}</span>
    </div>
  );
}

export function SkeletonRows({ rows = 3 }: { rows?: number }) {
  return (
    <div className="skeleton-list">
      {Array.from({ length: rows }).map((_, index) => (
        <div key={index} />
      ))}
    </div>
  );
}

export function Empty({
  title,
  text,
  action,
  icon: Icon = Inbox,
}: {
  title: string;
  text: string;
  action?: React.ReactNode;
  icon?: React.ElementType;
}) {
  return (
    <div className="empty-state">
      <div className="empty-icon">
        <Icon size={22} />
      </div>
      <b>{title}</b>
      <p>{text}</p>
      {action}
    </div>
  );
}

export function Modal({
  title,
  subtitle,
  children,
  onClose,
  size = 'md',
}: {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
  onClose: () => void;
  size?: 'md' | 'lg';
}) {
  return (
    <div
      className="modal-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <div className={cx('modal', size === 'lg' && 'modal-lg')}>
        <div className="modal-head">
          <div>
            <h3>{title}</h3>
            {subtitle && <p className="muted small">{subtitle}</p>}
          </div>
          <button className="icon-btn" onClick={onClose} aria-label="Close">
            <X size={18} />
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}
