import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Building2, Plus } from 'lucide-react';
import { clientsApi, projectsApi } from '../api';
import { useApp } from '../context/AppContext';
import type { Client, Project } from '../types';
import { Empty, ErrorPanel, Modal, PageHeading } from '../components/ui';

export default function ClientsPage() {
  const { workspace } = useApp();
  const queryClient = useQueryClient();
  const agencyId = workspace!.agency_id;
  const [open, setOpen] = useState(false);
  const [name, setName] = useState('');

  const clientsQuery = useQuery({
    queryKey: ['clients', agencyId],
    queryFn: async () => (await clientsApi.list(agencyId)).data as Client[],
  });
  const projectsQuery = useQuery({
    queryKey: ['projects', agencyId],
    queryFn: async () => (await projectsApi.list(agencyId)).data as Project[],
  });

  const projectCount = (clientId: string) =>
    (projectsQuery.data ?? []).filter((project) => project.client_id === clientId).length;

  const create = useMutation({
    mutationFn: () => clientsApi.create(agencyId, { name }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['clients'] });
      setName('');
      setOpen(false);
    },
  });

  return (
    <>
      <PageHeading
        eyebrow="Relationships"
        title="Clients"
        description="The client organizations connected to your agency."
        action={
          <button className="btn primary" onClick={() => setOpen(true)}>
            <Plus size={17} /> Add client
          </button>
        }
      />

      {clientsQuery.isError && <ErrorPanel error={clientsQuery.error} />}

      {clientsQuery.data?.length ? (
        <div className="client-grid">
          {clientsQuery.data.map((client) => (
            <div className="panel client-card" key={client.id}>
              <div className="client-avatar">
                <Building2 size={18} />
              </div>
              <div className="client-copy">
                <h3>{client.name}</h3>
                <p className="muted small">
                  {projectCount(client.id)} project{projectCount(client.id) === 1 ? '' : 's'}
                </p>
              </div>
              <span className="chip green">Active</span>
            </div>
          ))}
        </div>
      ) : (
        !clientsQuery.isLoading && (
          <div className="panel">
            <Empty
              title="Build your client list"
              text="Add a client organization before creating its projects."
              icon={Building2}
              action={
                <button className="btn primary" onClick={() => setOpen(true)}>
                  <Plus size={16} /> Add client
                </button>
              }
            />
          </div>
        )
      )}

      {open && (
        <Modal
          title="Add a client"
          subtitle="Clients can be invited into a portal that only shows their work."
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
              Client or organization name
              <input
                value={name}
                onChange={(event) => setName(event.target.value)}
                placeholder="e.g. Acme Technologies"
                required
              />
            </label>
            <div className="modal-actions">
              <button type="button" className="btn secondary" onClick={() => setOpen(false)}>
                Cancel
              </button>
              <button className="btn primary" disabled={create.isPending}>
                {create.isPending ? 'Saving…' : 'Create client'}
              </button>
            </div>
          </form>
        </Modal>
      )}
    </>
  );
}
