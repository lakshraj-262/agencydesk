import { useMemo, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  ArrowLeft,
  CalendarDays,
  CheckCircle2,
  Clock3,
  MessageSquare,
  Plus,
  UserPlus,
  Users,
  X,
} from 'lucide-react';
import {
  projectsApi,
  tasksApi,
  teamApi,
  timeApi,
  type TaskPayload,
} from '../api';
import { useApp } from '../context/AppContext';
import type {
  Project,
  ProjectMember,
  Task,
  TaskPriority,
  TaskStatus,
  TeamMember,
  TimeSummary,
  Visibility,
} from '../types';
import {
  Avatar,
  Chip,
  Empty,
  ErrorPanel,
  Modal,
  PageHeading,
  PriorityTag,
  SkeletonRows,
  VisibilityTag,
} from '../components/ui';
import { TaskDrawer } from '../components/TaskDrawer';
import { cx, dueMeta, formatHours, statusLabel } from '../lib/format';

const COLUMNS: { id: TaskStatus; label: string }[] = [
  { id: 'todo', label: 'To do' },
  { id: 'in_progress', label: 'In progress' },
  { id: 'completed', label: 'Completed' },
];

export default function ProjectDetailPage() {
  const { projectId = '' } = useParams();
  const navigate = useNavigate();
  const { workspace } = useApp();
  const queryClient = useQueryClient();
  const agencyId = workspace!.agency_id;
  const isAdmin = workspace?.role === 'agency_admin';
  const isClient = workspace?.role === 'client_user';
  const isStaff = !isClient;

  const [activeTask, setActiveTask] = useState<Task | null>(null);
  const [filter, setFilter] = useState<'all' | TaskStatus>('all');
  const [newTaskOpen, setNewTaskOpen] = useState(false);
  const [teamOpen, setTeamOpen] = useState(false);

  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState<TaskPriority>('medium');
  const [visibility, setVisibility] = useState<Visibility>('internal');
  const [assigneeId, setAssigneeId] = useState('');
  const [dueDate, setDueDate] = useState('');

  const projectsQuery = useQuery({
    queryKey: ['projects', agencyId],
    queryFn: async () => (await projectsApi.list(agencyId)).data as Project[],
  });
  const project = projectsQuery.data?.find((item) => item.id === projectId);

  const tasksQuery = useQuery({
    queryKey: ['tasks', projectId],
    queryFn: async () => (await tasksApi.list(agencyId, projectId)).data as Task[],
  });
  const tasks = tasksQuery.data ?? [];

  const timeQuery = useQuery({
    queryKey: ['time-summary', projectId],
    queryFn: async () => (await timeApi.summary(agencyId, projectId)).data as TimeSummary,
    enabled: isStaff,
  });

  const membersQuery = useQuery({
    queryKey: ['project-members', projectId],
    queryFn: async () =>
      (await teamApi.projectMembers(agencyId, projectId)).data as ProjectMember[],
    enabled: isAdmin,
  });
  const agencyMembersQuery = useQuery({
    queryKey: ['members', agencyId],
    queryFn: async () => (await teamApi.members(agencyId)).data as TeamMember[],
    enabled: isAdmin && teamOpen,
  });

  const visibleTasks = useMemo(
    () => (filter === 'all' ? tasks : tasks.filter((task) => task.status === filter)),
    [tasks, filter],
  );

  const createTask = useMutation({
    mutationFn: () => {
      const payload: TaskPayload = {
        title,
        description,
        priority,
        visibility,
        status: 'todo',
      };
      if (isAdmin && assigneeId) payload.assignee_id = assigneeId;
      if (dueDate) payload.due_date = dueDate;
      return tasksApi.create(agencyId, projectId, payload);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks', projectId] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
      queryClient.invalidateQueries({ queryKey: ['time-summary', projectId] });
      setNewTaskOpen(false);
      setTitle('');
      setDescription('');
      setPriority('medium');
      setVisibility('internal');
      setAssigneeId('');
      setDueDate('');
    },
  });

  const addMember = useMutation({
    mutationFn: (userId: string) => teamApi.assign(agencyId, projectId, userId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['project-members', projectId] });
    },
  });

  const removeMember = useMutation({
    mutationFn: (userId: string) => teamApi.remove(agencyId, projectId, userId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['project-members', projectId] });
      queryClient.invalidateQueries({ queryKey: ['tasks', projectId] });
    },
  });

  const assignedIds = new Set((membersQuery.data ?? []).map((member) => member.user_id));
  const assignable = (agencyMembersQuery.data ?? []).filter(
    (member) => member.role === 'agency_member' && !assignedIds.has(member.user_id),
  );

  const done = tasks.filter((task) => task.status === 'completed').length;
  const percent = tasks.length ? Math.round((done / tasks.length) * 100) : 0;

  // Keep the open drawer in sync with the latest server state.
  const liveTask = activeTask
    ? tasks.find((task) => task.id === activeTask.id) ?? activeTask
    : null;

  return (
    <>
      <button className="back-link" onClick={() => navigate('/projects')}>
        <ArrowLeft size={16} /> All projects
      </button>

      <PageHeading
        eyebrow="Project workspace"
        title={project?.name || 'Project'}
        description={project?.description || 'Plan, discuss and deliver work in one place.'}
        action={
          isStaff ? (
            <div className="heading-actions">
              {isAdmin && (
                <button className="btn secondary" onClick={() => setTeamOpen(true)}>
                  <Users size={16} /> Team
                </button>
              )}
              <button className="btn primary" onClick={() => setNewTaskOpen(true)}>
                <Plus size={17} /> Add task
              </button>
            </div>
          ) : undefined
        }
      />

      <div className="project-summary">
        <div className="summary-item">
          <span className="summary-label">Progress</span>
          <b>{percent}%</b>
          <div className="progress-track">
            <span style={{ width: `${percent}%` }} />
          </div>
        </div>
        <div className="summary-item">
          <span className="summary-label">Tasks</span>
          <b>
            {done} / {tasks.length}
          </b>
          <small className="muted">completed</small>
        </div>
        {isStaff && (
          <div className="summary-item">
            <span className="summary-label">Hours logged</span>
            <b>{formatHours(timeQuery.data?.total_hours)}</b>
            <small className="muted">
              {timeQuery.data ? `${timeQuery.data.total_minutes} min recorded` : '—'}
            </small>
          </div>
        )}
        <div className="summary-item">
          <span className="summary-label">View</span>
          <b>{isClient ? 'Client portal' : workspace?.role === 'agency_admin' ? 'Admin' : 'Team member'}</b>
          <small className="muted">
            {isClient ? 'Client-visible tasks only' : 'Full project access'}
          </small>
        </div>
      </div>

      {tasksQuery.isError && <ErrorPanel error={tasksQuery.error} />}

      <div className="board-toolbar">
        <div className="filter-tabs">
          {(['all', ...COLUMNS.map((column) => column.id)] as ('all' | TaskStatus)[]).map(
            (value) => (
              <button
                key={value}
                className={filter === value ? 'selected' : ''}
                onClick={() => setFilter(value)}
              >
                {value === 'all' ? 'All tasks' : statusLabel(value)}
              </button>
            ),
          )}
        </div>
        <Chip tone={isClient ? 'brand' : 'soft'}>
          {tasks.length} task{tasks.length === 1 ? '' : 's'}
        </Chip>
      </div>

      {tasksQuery.isLoading ? (
        <div className="panel">
          <SkeletonRows />
        </div>
      ) : (
        <div className="kanban">
          {COLUMNS.map((column) => {
            const list = visibleTasks.filter((task) => task.status === column.id);
            return (
              <section className={cx('kanban-column', `col-${column.id}`)} key={column.id}>
                <div className="column-head">
                  <span className={cx('column-dot', column.id)} />
                  <b>{column.label}</b>
                  <span className="count-bubble">{list.length}</span>
                </div>
                {list.map((task) => {
                  const due = dueMeta(task.due_date);
                  return (
                    <button className="task-card" key={task.id} onClick={() => setActiveTask(task)}>
                      <div className="task-card-top">
                        <PriorityTag priority={task.priority} />
                        <VisibilityTag visibility={task.visibility} compact />
                      </div>
                      <b>{task.title}</b>
                      {task.description && <p>{task.description}</p>}
                      <div className="task-card-foot">
                        <span className={cx('due-text', due.tone)}>
                          <CalendarDays size={13} /> {due.label}
                        </span>
                        <span className="task-assignee">
                          {task.assignee_name ? (
                            <>
                              <Avatar name={task.assignee_name} size="sm" />
                              {task.assignee_name.split(' ')[0]}
                            </>
                          ) : (
                            <em>Unassigned</em>
                          )}
                        </span>
                      </div>
                    </button>
                  );
                })}
                {!list.length && <div className="column-empty">No tasks here</div>}
              </section>
            );
          })}
        </div>
      )}

      {!tasksQuery.isLoading && !tasks.length && isStaff && (
        <div className="panel mt-6">
          <Empty
            title="No tasks yet"
            text="Add the first task to start tracking work for this project."
            icon={CheckCircle2}
            action={
              <button className="btn primary" onClick={() => setNewTaskOpen(true)}>
                <Plus size={16} /> Add task
              </button>
            }
          />
        </div>
      )}

      {newTaskOpen && (
        <Modal
          title="Create task"
          subtitle="Tasks default to internal. Mark client-visible when the client should see them."
          onClose={() => setNewTaskOpen(false)}
          size="lg"
        >
          <form
            className="form-stack"
            onSubmit={(event) => {
              event.preventDefault();
              createTask.mutate();
            }}
          >
            {createTask.isError && <ErrorPanel error={createTask.error} />}
            <label>
              Task title
              <input
                value={title}
                onChange={(event) => setTitle(event.target.value)}
                placeholder="What needs to be done?"
                required
              />
            </label>
            <label>
              Description <span className="muted">(optional)</span>
              <textarea
                value={description}
                onChange={(event) => setDescription(event.target.value)}
                rows={3}
                placeholder="Add supporting detail…"
              />
            </label>
            <div className="form-row">
              <label>
                Priority
                <select
                  value={priority}
                  onChange={(event) => setPriority(event.target.value as TaskPriority)}
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                </select>
              </label>
              <label>
                Visibility
                <select
                  value={visibility}
                  onChange={(event) => setVisibility(event.target.value as Visibility)}
                >
                  <option value="internal">Internal (agency only)</option>
                  <option value="client_visible">Client visible</option>
                </select>
              </label>
            </div>
            <div className="form-row">
              {isAdmin && (
                <label>
                  Assignee
                  <select
                    value={assigneeId}
                    onChange={(event) => setAssigneeId(event.target.value)}
                  >
                    <option value="">Unassigned</option>
                    {membersQuery.data?.map((member) => (
                      <option key={member.user_id} value={member.user_id}>
                        {member.name}
                      </option>
                    ))}
                  </select>
                </label>
              )}
              <label>
                Due date
                <input
                  type="date"
                  value={dueDate}
                  onChange={(event) => setDueDate(event.target.value)}
                />
              </label>
            </div>
            <div className="modal-actions">
              <button type="button" className="btn secondary" onClick={() => setNewTaskOpen(false)}>
                Cancel
              </button>
              <button className="btn primary" disabled={createTask.isPending}>
                {createTask.isPending ? 'Creating…' : 'Create task'}
              </button>
            </div>
          </form>
        </Modal>
      )}

      {teamOpen && (
        <Modal
          title="Project team"
          subtitle="Only assigned members can be task assignees. Removing a member unassigns their tasks."
          onClose={() => setTeamOpen(false)}
          size="lg"
        >
          <div className="team-panel">
            <div className="team-section">
              <h4>Assigned members</h4>
              {membersQuery.isLoading ? (
                <SkeletonRows rows={2} />
              ) : membersQuery.data?.length ? (
                <div className="member-list">
                  {membersQuery.data.map((member) => (
                    <div className="member-row" key={member.user_id}>
                      <Avatar name={member.name} size="sm" />
                      <div className="member-copy">
                        <b>{member.name}</b>
                        <small>{member.email}</small>
                      </div>
                      <button
                        className="mini-action request"
                        onClick={() => removeMember.mutate(member.user_id)}
                        disabled={removeMember.isPending}
                      >
                        <X size={13} /> Remove
                      </button>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="muted small">No members assigned to this project yet.</p>
              )}
              {removeMember.isError && <ErrorPanel error={removeMember.error} />}
            </div>
            <div className="team-section">
              <h4>Add a team member</h4>
              {assignable.length ? (
                <div className="member-list">
                  {assignable.map((member) => (
                    <div className="member-row" key={member.user_id}>
                      <Avatar name={member.name} size="sm" />
                      <div className="member-copy">
                        <b>{member.name}</b>
                        <small>{member.email}</small>
                      </div>
                      <button
                        className="mini-action approve"
                        onClick={() => addMember.mutate(member.user_id)}
                        disabled={addMember.isPending}
                      >
                        <UserPlus size={13} /> Add
                      </button>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="muted small">
                  Every agency member is already assigned to this project.
                </p>
              )}
              {addMember.isError && <ErrorPanel error={addMember.error} />}
            </div>
            <div className="team-note">
              <Clock3 size={14} /> Tip: removing a member keeps their logged time but clears
              them from any tasks they own.
            </div>
          </div>
        </Modal>
      )}

      {liveTask && (
        <TaskDrawer
          task={liveTask}
          projectId={projectId}
          members={membersQuery.data ?? []}
          onClose={() => setActiveTask(null)}
        />
      )}

      <div className="board-hint">
        <MessageSquare size={14} /> Open any task to comment, upload files for approval and log time.
      </div>
    </>
  );
}
