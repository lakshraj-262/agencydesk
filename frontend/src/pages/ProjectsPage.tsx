import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { FolderKanban, Plus, Search } from 'lucide-react';
import { clientsApi, dashboardApi, projectsApi } from '../api';
import { useApp } from '../context/AppContext';
import type { Client, Dashboard, Project } from '../types';
import { Empty, ErrorPanel, Modal, PageHeading } from '../components/ui';
import { formatHours } from '../lib/format';

export default function ProjectsPage() {
  const { workspace } = useApp();
  const queryClient = useQueryClient();
  const isAdmin = workspace?.role === 'agency_admin';
  const agencyId = workspace!.agency_id;

  const [search, setSearch] = useState('');
  const [open, setOpen] = useState(false);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [clientId, setClientId] = useState('');

  const projectsQuery = useQuery({
    queryKey: ['projects', agencyId],
    queryFn: async () => (await projectsApi.list(agencyId)).data as Project[],
  });
  const dashboardQuery = useQuery({
    queryKey: ['dashboard', agencyId],
    queryFn: async () => (await dashboardApi.get(agencyId)).data as Dashboard,
  });
  const clientsQuery = useQuery({
    queryKey: ['clients', agencyId],
    queryFn: async () => (await clientsApi.list(agencyId)).data as Client[],
    enabled: isAdmin,
  });

  const metrics = useMemo(() => {
    const map = new Map<
      string,
      { total: number; completed: number; hours: number | null }
    >();
    dashboardQuery.data?.projects.forEach((project) => {
      const total =
        project.task_counts.todo +
        project.task_counts.in_progress +
        project.task_counts.completed;
      map.set(project.project_id, {
        total,
        completed: project.task_counts.completed,
        hours: project.total_hours ?? null,
      });
    });
    return map;
  }, [dashboardQuery.data]);

  const filtered = useMemo(() => {
    const term = search.trim().toLowerCase();
    const list = projectsQuery.data ?? [];
    if (!term) return list;
    return list.filter(
      (project) =>
        project.name.toLowerCase().includes(term) ||
        (project.description ?? '').toLowerCase().includes(term),
    );
  }, [projectsQuery.data, search]);

  const create = useMutation({
    mutationFn: () =>
      projectsApi.create(agencyId, { name, description, client_id: clientId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
      setOpen(false);
      setName('');
      setDescription('');
      setClientId('');
    },
  });

  return (
    <>
      <PageHeading
        eyebrow="Delivery"
        title="Projects"
        description="Keep every engagement moving, from kickoff to delivery."
        action={
          isAdmin ? (
            <button className="btn primary" onClick={() => setOpen(true)}>
              <Plus size={17} /> New project
            </button>
          ) : undefined
        }
      />

      {projectsQuery.isError && <ErrorPanel error={projectsQuery.error} />}

      <div className="toolbar">
        <div className="search-box">
          <Search size={16} />
          <input
            placeholder="Search projects…"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>
        <span className="muted small">
          {filtered.length} project{filtered.length === 1 ? '' : 's'}
        </span>
      </div>

      {projectsQuery.isLoading ? (
        <div className="project-grid">
          {[1, 2, 3].map((key) => (
            <div className="skeleton project-skeleton" key={key} />
          ))}
        </div>
      ) : filtered.length ? (
        <div className="project-grid">
          {filtered.map((project) => {
            const metric = metrics.get(project.id);
            const total = metric?.total ?? 0;
            const percent = total ? Math.round(((metric?.completed ?? 0) / total) * 100) : 0;
            return (
              <Link to={`/projects/${project.id}`} className="project-card" key={project.id}>
                <div className="card-topline">
                  <span className="project-glyph large">
                    <FolderKanban size={20} />
                  </span>
                  <span className="chip soft">{total} tasks</span>
                </div>
                <h3>{project.name}</h3>
                <p className="muted clamp">
                  {project.description || 'Project workspace and delivery tracking.'}
                </p>
                <div className="project-card-bottom">
                  <div className="progress-track">
                    <span style={{ width: `${percent}%` }} />
                  </div>
                  <div className="project-card-meta">
                    <span>
                      {metric?.completed ?? 0} of {total} completed
                      {workspace?.role !== 'client_user' && metric?.hours != null
                        ? ` · ${formatHours(metric.hours)}`
                        : ''}
                    </span>
                    <b>{percent}%</b>
                  </div>
                </div>
              </Link>
            );
          })}
        </div>
      ) : (
        <div className="panel">
          <Empty
            title={search ? 'No projects match your search' : 'Your projects will live here'}
            text={
              isAdmin
                ? 'Create a project to bring clients, tasks and delivery into one place.'
                : 'No projects are currently visible in this workspace.'
            }
            action={
              isAdmin && !search ? (
                <button className="btn primary" onClick={() => setOpen(true)}>
                  <Plus size={16} /> Create project
                </button>
              ) : undefined
            }
          />
        </div>
      )}

      {open && (
        <Modal
          title="Create a project"
          subtitle="Projects belong to a client and hold their tasks."
          onClose={() => setOpen(false)}
        >
          <form
            className="form-stack"
            onSubmit={(event) => {
              event.preventDefault();
              create.mutate();
            }}
          >
            {create.isError && <ErrorPanel error={create.error} />}
            <label>
              Project name
              <input
                value={name}
                onChange={(event) => setName(event.target.value)}
                placeholder="e.g. Website redesign"
                required
              />
            </label>
            <label>
              Client
              <select
                value={clientId}
                onChange={(event) => setClientId(event.target.value)}
                required
              >
                <option value="">Choose a client</option>
                {clientsQuery.data?.map((client) => (
                  <option key={client.id} value={client.id}>
                    {client.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Description <span className="muted">(optional)</span>
              <textarea
                value={description}
                onChange={(event) => setDescription(event.target.value)}
                rows={3}
                placeholder="What are you delivering?"
              />
            </label>
            <div className="modal-actions">
              <button type="button" className="btn secondary" onClick={() => setOpen(false)}>
                Cancel
              </button>
              <button className="btn primary" disabled={create.isPending || !clientId}>
                {create.isPending ? 'Creating…' : 'Create project'}
              </button>
            </div>
          </form>
        </Modal>
      )}
    </>
  );
}
