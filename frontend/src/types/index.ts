export type Role = 'agency_admin' | 'agency_member' | 'client_user';

export type TaskStatus = 'todo' | 'in_progress' | 'completed';
export type TaskPriority = 'low' | 'medium' | 'high';
export type Visibility = 'internal' | 'client_visible';
export type ApprovalStatus = 'pending' | 'approved' | 'needs_changes';

export interface AgencyMembership {
  agency_id: string;
  agency_name: string;
  role: 'agency_admin' | 'agency_member';
}

export interface ClientMembership {
  agency_id: string;
  agency_name: string;
  client_id: string;
  client_name: string;
}

export interface User {
  id: string;
  name: string;
  email: string;
  agency_memberships: AgencyMembership[];
  client_memberships: ClientMembership[];
}

export interface Workspace {
  agency_id: string;
  agency_name: string;
  role: Role;
  client_id?: string;
  client_name?: string;
  key: string;
}

export interface TaskCounts {
  todo: number;
  in_progress: number;
  completed: number;
}

export interface ProjectDashboard {
  project_id: string;
  project_name: string;
  task_counts: TaskCounts;
  total_minutes?: number | null;
  total_hours?: number | null;
}

export interface Dashboard {
  agency_id: string;
  role: Role;
  total_projects: number;
  task_counts: TaskCounts;
  total_minutes?: number | null;
  total_hours?: number | null;
  projects: ProjectDashboard[];
}

export interface Project {
  id: string;
  agency_id: string;
  client_id: string;
  name: string;
  description?: string | null;
}

export interface Client {
  id: string;
  agency_id: string;
  name: string;
}

export interface Task {
  id: string;
  agency_id: string;
  project_id: string;
  title: string;
  description?: string | null;
  status: TaskStatus;
  priority: TaskPriority;
  assignee_id?: string | null;
  assignee_name?: string | null;
  due_date?: string | null;
  visibility: Visibility;
}

export interface Comment {
  id: string;
  agency_id: string;
  task_id: string;
  user_id: string;
  content: string;
  visibility: Visibility;
  created_at: string;
  author_name?: string | null;
}

export interface TimeEntry {
  id: string;
  agency_id: string;
  task_id: string;
  user_id: string;
  duration_minutes: number;
  note?: string | null;
  entry_date: string;
  created_at: string;
}

export interface TimeSummary {
  project_id: string;
  total_minutes: number;
  total_hours: number;
}

export interface FileRecord {
  id: string;
  agency_id: string;
  task_id: string;
  uploaded_by: string;
  file_name: string;
  visibility: Visibility;
  approval_status: ApprovalStatus;
  created_at: string;
}

export interface FileReview {
  id: string;
  file_id: string;
  reviewed_by: string;
  status: ApprovalStatus;
  note?: string | null;
  created_at: string;
}

export interface TeamMember {
  user_id: string;
  name: string;
  email: string;
  role: string;
  joined_at?: string;
}

export interface ProjectMember {
  user_id: string;
  name: string;
  email: string;
  assigned_at?: string;
}

export interface Invitation {
  id: string;
  agency_id: string;
  email: string;
  role: string;
  client_id?: string | null;
  status: string;
  expires_at: string;
  created_at: string;
  accepted_at?: string | null;
}
