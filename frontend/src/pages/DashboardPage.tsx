import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import {
  Activity,
  BarChart3,
  CheckCircle2,
  ChevronRight,
  Clock3,
  FolderKanban,
  Lock,
} from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { dashboardApi } from '../api';
import { useApp } from '../context/AppContext';
import type { Dashboard } from '../types';
import { Empty, ErrorPanel, PageHeading, SkeletonRows, Stat } from '../components/ui';
import { formatHours, greeting } from '../lib/format';

const STATUS_COLORS = ['#f0a44a', '#7c6ce8', '#31b57e'];

export default function DashboardPage() {
  const { workspace } = useApp();
  const isClient = workspace?.role === 'client_user';
  const query = useQuery({
    queryKey: ['dashboard', workspace?.agency_id],
    queryFn: async () =>
      (await dashboardApi.get(workspace!.agency_id)).data as Dashboard,
    enabled: !!workspace,
  });

  const data = query.data;
  const counts = data?.task_counts ?? { todo: 0, in_progress: 0, completed: 0 };
  const totalTasks = counts.todo + counts.in_progress + counts.completed;
  const completion = totalTasks ? Math.round((counts.completed / totalTasks) * 100) : 0;
  const chart = [
    { name: 'To do', count: counts.todo },
    { name: 'In progress', count: counts.in_progress },
    { name: 'Completed', count: counts.completed },
  ];

  return (
    <>
      <PageHeading
        eyebrow="Your overview"
        title={`${greeting()}, ${workspace?.client_name || workspace?.agency_name}.`}
        description={
          isClient
            ? 'A live view of the work your agency is delivering for you.'
            : "Here's what's happening across your workspace right now."
        }
        action={
          <span className="live-pill">
            <span className="live-dot" /> Live workspace
          </span>
        }
      />

      {query.isError && <ErrorPanel error={query.error} />}

      <div className="stats-grid">
        <Stat
          label="Active projects"
          value={data?.total_projects ?? '—'}
          sub="Projects in this workspace"
          icon={FolderKanban}
          accent="blue"
        />
        <Stat
          label="To do"
          value={counts.todo}
          sub="Waiting to be started"
          icon={Activity}
          accent="amber"
        />
        <Stat
          label="In progress"
          value={counts.in_progress}
          sub="Currently in flight"
          icon={Clock3}
          accent="violet"
        />
        <Stat
          label="Completed"
          value={counts.completed}
          sub={`${completion}% of all tasks`}
          icon={CheckCircle2}
          accent="green"
        />
      </div>

      <div className="dashboard-grid">
        <section className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <h3>Task progress</h3>
              <p className="muted">A snapshot of work by status</p>
            </div>
            <span className="chip soft">
              <BarChart3 size={12} /> {totalTasks} tasks
            </span>
          </div>
          <div className="chart-wrap">
            {query.isLoading ? (
              <div className="skeleton chart-skeleton" />
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chart} barSize={46}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--border)" />
                  <XAxis
                    dataKey="name"
                    axisLine={false}
                    tickLine={false}
                    tick={{ fill: 'var(--muted)', fontSize: 12 }}
                  />
                  <YAxis
                    allowDecimals={false}
                    axisLine={false}
                    tickLine={false}
                    tick={{ fill: 'var(--muted)', fontSize: 12 }}
                  />
                  <Tooltip
                    cursor={{ fill: 'var(--surface-soft)' }}
                    contentStyle={{
                      background: 'var(--panel)',
                      border: '1px solid var(--border)',
                      borderRadius: 12,
                      color: 'var(--text)',
                    }}
                  />
                  <Bar dataKey="count" radius={[8, 8, 0, 0]}>
                    {chart.map((entry, index) => (
                      <Cell key={entry.name} fill={STATUS_COLORS[index]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </section>

        <section className="panel hours-panel">
          <div className="panel-heading">
            <div>
              <h3>Time tracked</h3>
              <p className="muted">Recorded team effort</p>
            </div>
            <span className="stat-icon blue">
              {isClient ? <Lock size={18} /> : <Clock3 size={18} />}
            </span>
          </div>
          <div className="hours-number">
            {isClient ? 'Private' : formatHours(data?.total_hours)}
          </div>
          <p className="muted small">
            {isClient
              ? 'Time tracking is only visible to agency staff.'
              : 'Total hours logged across every project in this workspace.'}
          </p>
          <div className="hours-foot">
            <span>Project coverage</span>
            <b>{data?.total_projects ?? 0} projects</b>
          </div>
        </section>
      </div>

      <section className="panel projects-panel">
        <div className="panel-heading">
          <div>
            <h3>Project pulse</h3>
            <p className="muted">A quick look at the work in motion</p>
          </div>
          <Link className="text-link" to="/projects">
            View all projects <ChevronRight size={15} />
          </Link>
        </div>
        {query.isLoading ? (
          <SkeletonRows />
        ) : data?.projects?.length ? (
          <div className="project-pulse-list">
            {data.projects.slice(0, 5).map((project) => {
              const projectTotal =
                project.task_counts.todo +
                project.task_counts.in_progress +
                project.task_counts.completed;
              const percent = projectTotal
                ? Math.round((project.task_counts.completed / projectTotal) * 100)
                : 0;
              return (
                <Link
                  to={`/projects/${project.project_id}`}
                  className="pulse-row"
                  key={project.project_id}
                >
                  <div className="project-glyph">
                    <FolderKanban size={18} />
                  </div>
                  <div className="pulse-main">
                    <b>{project.project_name}</b>
                    <small>
                      {projectTotal} tasks
                      {!isClient && ` · ${formatHours(project.total_hours)} logged`}
                    </small>
                  </div>
                  <div className="pulse-progress">
                    <div className="progress-track">
                      <span style={{ width: `${percent}%` }} />
                    </div>
                    <small>{percent}% complete</small>
                  </div>
                  <ChevronRight size={17} className="muted-icon" />
                </Link>
              );
            })}
          </div>
        ) : (
          <Empty
            title="No project activity yet"
            text="Projects will appear here as soon as work is available in this workspace."
          />
        )}
      </section>
    </>
  );
}
