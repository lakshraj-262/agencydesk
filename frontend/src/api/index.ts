import { api } from './client';
import type {
  ApprovalStatus,
  TaskPriority,
  TaskStatus,
  Visibility,
} from '../types';

export interface TaskPayload {
  title?: string;
  description?: string | null;
  status?: TaskStatus;
  priority?: TaskPriority;
  assignee_id?: string | null;
  due_date?: string | null;
  visibility?: Visibility;
}

export interface InvitePayload {
  email: string;
  role: 'agency_admin' | 'agency_member' | 'client_user';
  client_id?: string;
}

export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  me: () => api.get('/auth/me'),
  logout: (refresh_token: string) => api.post('/auth/logout', { refresh_token }),
};

export const clientsApi = {
  list: (agencyId: string) => api.get(`/clients/${agencyId}`),
  create: (agencyId: string, data: { name: string }) =>
    api.post(`/clients/${agencyId}`, data),
};

export const projectsApi = {
  list: (agencyId: string) => api.get(`/projects/${agencyId}`),
  create: (
    agencyId: string,
    data: { client_id: string; name: string; description?: string },
  ) => api.post(`/projects/${agencyId}`, data),
};

export const tasksApi = {
  list: (agencyId: string, projectId: string) =>
    api.get(`/tasks/${agencyId}/${projectId}`),
  create: (agencyId: string, projectId: string, data: TaskPayload) =>
    api.post(`/tasks/${agencyId}/${projectId}`, data),
  update: (
    agencyId: string,
    projectId: string,
    taskId: string,
    data: TaskPayload,
  ) => api.patch(`/tasks/${agencyId}/${projectId}/${taskId}`, data),
};

export const commentsApi = {
  list: (agencyId: string, projectId: string, taskId: string) =>
    api.get(`/comments/${agencyId}/${projectId}/${taskId}`),
  create: (
    agencyId: string,
    projectId: string,
    taskId: string,
    data: { content: string; visibility: Visibility },
  ) => api.post(`/comments/${agencyId}/${projectId}/${taskId}`, data),
};

export const timeApi = {
  list: (agencyId: string, projectId: string) =>
    api.get(`/time-entries/${agencyId}/${projectId}`),
  summary: (agencyId: string, projectId: string) =>
    api.get(`/time-entries/${agencyId}/${projectId}/summary`),
  create: (
    agencyId: string,
    projectId: string,
    taskId: string,
    data: { duration_minutes: number; note?: string; entry_date: string },
  ) => api.post(`/time-entries/${agencyId}/${projectId}/${taskId}`, data),
};

export const filesApi = {
  list: (agencyId: string, projectId: string, taskId: string) =>
    api.get(`/files/${agencyId}/${projectId}/${taskId}`),
  upload: (
    agencyId: string,
    projectId: string,
    taskId: string,
    file: File,
    visibility: Visibility,
  ) => {
    const form = new FormData();
    form.append('uploaded_file', file);
    form.append('visibility', visibility);
    return api.post(`/files/${agencyId}/${projectId}/${taskId}`, form);
  },
  download: (
    agencyId: string,
    projectId: string,
    taskId: string,
    fileId: string,
  ) =>
    api.get(`/files/${agencyId}/${projectId}/${taskId}/${fileId}/download`, {
      responseType: 'blob',
    }),
  review: (
    agencyId: string,
    projectId: string,
    taskId: string,
    fileId: string,
    data: { status: Exclude<ApprovalStatus, 'pending'>; note?: string },
  ) => api.post(`/files/${agencyId}/${projectId}/${taskId}/${fileId}/review`, data),
};

export const dashboardApi = {
  get: (agencyId: string) => api.get(`/dashboard/${agencyId}`),
};

export const teamApi = {
  members: (agencyId: string) => api.get(`/agencies/${agencyId}/members`),
  invitations: (agencyId: string) => api.get(`/invitations/${agencyId}`),
  invite: (agencyId: string, data: InvitePayload) =>
    api.post(`/invitations/${agencyId}/create`, data),
  revoke: (agencyId: string, invitationId: string) =>
    api.post(`/invitations/${agencyId}/${invitationId}/revoke`),
  projectMembers: (agencyId: string, projectId: string) =>
    api.get(`/projects/${agencyId}/${projectId}/members`),
  assign: (agencyId: string, projectId: string, userId: string) =>
    api.post(`/projects/${agencyId}/${projectId}/members/${userId}`),
  remove: (agencyId: string, projectId: string, userId: string) =>
    api.delete(`/projects/${agencyId}/${projectId}/members/${userId}`),
};
