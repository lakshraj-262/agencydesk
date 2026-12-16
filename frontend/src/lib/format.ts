import type { Role, TaskStatus, Visibility } from '../types';

export const cx = (...values: (string | false | null | undefined)[]) =>
  values.filter(Boolean).join(' ');

export const initials = (name?: string | null) =>
  (name || '?')
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? '')
    .join('');

export const formatHours = (hours?: number | null) =>
  hours == null ? '—' : `${Math.round(hours * 10) / 10}h`;

export const formatMinutes = (minutes?: number | null) => {
  if (minutes == null) return '—';
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  if (hours && rest) return `${hours}h ${rest}m`;
  if (hours) return `${hours}h`;
  return `${rest}m`;
};

export const formatDate = (value?: string | null) => {
  if (!value) return 'Not set';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return 'Not set';
  return date.toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
};

export const formatDateTime = (value?: string | null) => {
  if (!value) return '';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '';
  return date.toLocaleString(undefined, {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
};

export const relativeTime = (value?: string | null) => {
  if (!value) return '';
  const date = new Date(value).getTime();
  if (Number.isNaN(date)) return '';
  const diff = Date.now() - date;
  const minute = 60_000;
  const hour = 60 * minute;
  const day = 24 * hour;
  if (diff < minute) return 'just now';
  if (diff < hour) return `${Math.floor(diff / minute)}m ago`;
  if (diff < day) return `${Math.floor(diff / hour)}h ago`;
  if (diff < 7 * day) return `${Math.floor(diff / day)}d ago`;
  return formatDate(value);
};

export const dueMeta = (value?: string | null) => {
  if (!value) return { label: 'No due date', tone: 'none' as const };
  const due = new Date(`${value}T00:00:00`);
  if (Number.isNaN(due.getTime())) return { label: 'No due date', tone: 'none' as const };
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const days = Math.round((due.getTime() - today.getTime()) / 86_400_000);
  const label = days === 0 ? 'Due today' : days === 1 ? 'Due tomorrow'
    : days < 0 ? `Overdue ${Math.abs(days)}d` : `Due ${formatDate(value)}`;
  const tone = days < 0 ? 'danger' as const : days <= 2 ? 'warn' as const : 'normal' as const;
  return { label, tone };
};

export const roleLabel = (role: Role | string) =>
  role === 'agency_admin'
    ? 'Agency admin'
    : role === 'agency_member'
      ? 'Team member'
      : 'Client portal';

export const statusLabel = (status: TaskStatus | string) =>
  status === 'todo' ? 'To do' : status === 'in_progress' ? 'In progress' : 'Completed';

export const visibilityLabel = (visibility: Visibility | string) =>
  visibility === 'client_visible' ? 'Client visible' : 'Internal';

export const approvalLabel = (status: string) =>
  status === 'approved'
    ? 'Approved'
    : status === 'needs_changes'
      ? 'Needs changes'
      : 'Awaiting review';

export const greeting = () => {
  const hour = new Date().getHours();
  if (hour < 12) return 'Good morning';
  if (hour < 18) return 'Good afternoon';
  return 'Good evening';
};
