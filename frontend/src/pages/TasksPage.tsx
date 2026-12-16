import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { CheckCircle2, Search } from 'lucide-react';
import { projectsApi, tasksApi } from '../api';
import { useApp } from '../context/AppContext';
import type { Project, Task, TaskStatus } from '../types';
import { Empty, ErrorPanel, PageHeading, SkeletonRows } from '../components/ui';
import { cx, dueMeta, statusLabel, visibilityLabel } from '../lib/format';

type Filter = 'all' | TaskStatus;

const FILTERS: Filter[] = ['all', 'todo', 'in_progress', 'completed'];

interface TaskRow extends Task {
  projectName: string;
}

export default function TasksPage() {
  const { workspace } = useApp();
  const agencyId = workspace!.agency_id;
  const [filter, setFilter] = useState<Filter>('all');
  const [search, setSearch] = useState('');

  const query = useQuery({
    queryKey: ['all-tasks', agencyId],
    queryFn: async () => {
      const projects = (await projectsApi.list(agencyId)).data as Project[];
      const groups = await Promise.all(
        projects.map(async (project) => ({
          project,
          tasks: (await tasksApi.list(agencyId, project.id)).data as Task[],
        })),
      );
      return groups.flatMap((group) =>
        group.tasks.map((task) => ({ ...task, projectName: group.project.name })),
      );
    },
  });

  const rows = query.data ?? [];

  const visible = useMemo(() => {
    const term = search.trim().toLowerCase();
    return rows.filter((row) => {
      if (filter !== 'all' && row.status !== filter) return false;
      if (!term) return true;
      return (
        row.title.toLowerCase().includes(term) ||
        row.projectName.toLowerCase().includes(term) ||
        (row.assignee_name ?? '').toLowerCase().includes(term)
      );
    });
  }, [rows, filter, search]);

  return (
    <>
      <PageHeading
        eyebrow="Work management"
        title="Tasks"
        description="Every task across your projects, filtered the way you need it."
      />

      {query.isError && <ErrorPanel error={query.error} />}

      <div className="toolbar">
        <div className="filter-tabs">
          {FILTERS.map((value) => (
            <button
              key={value}
              className={filter === value ? 'selected' : ''}
              onClick={() => setFilter(value)}
            >
              {value === 'all' ? 'All tasks' : statusLabel(value)}
            </button>
          ))}
        </div>
        <div className="search-box">
          <Search size={16} />
          <input
            placeholder="Search tasks…"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>
      </div>

      <div className="panel table-panel">
        {query.isLoading ? (
          <SkeletonRows rows={5} />
        ) : visible.length ? (
          <div className="data-table">
            <div className="table-head">
              <span>Task</span>
              <span>Project</span>
              <span>Assignee</span>
              <span>Due</span>
              <span>Status</span>
            </div>
            {visible.map((row) => {
              const due = dueMeta(row.due_date);
              return (
                <Link
                  className="table-row"
                  key={row.id}
                  to={`/projects/${row.project_id}`}
                >
                  <div className="task-name-cell">
                    <b>{row.title}</b>
                    <small>{visibilityLabel(row.visibility)}</small>
                  </div>
                  <span>{row.projectName}</span>
                  <span>{row.assignee_name || 'Unassigned'}</span>
                  <span className={cx('due-text', due.tone)}>{due.label}</span>
                  <span className={cx('status-pill', row.status)}>{statusLabel(row.status)}</span>
                </Link>
              );
            })}
          </div>
        ) : (
          <Empty
            title="No tasks match this view"
            text="Try a different status filter or clear your search."
            icon={CheckCircle2}
          />
        )}
      </div>
    </>
  );
}
