import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Copy, Mail, UserPlus } from 'lucide-react';
import { clientsApi, teamApi, type InvitePayload } from '../api';
import { useApp } from '../context/AppContext';
import type { Client, Invitation, TeamMember } from '../types';
import { Avatar, Chip, ErrorPanel, Modal, PageHeading, SkeletonRows } from '../components/ui';
import { formatDate, roleLabel } from '../lib/format';

interface InviteResult {
  token: string;
  invitation: { email: string; role: string };
}

export default function TeamPage() {
  const { workspace } = useApp();
  const queryClient = useQueryClient();
  const agencyId = workspace!.agency_id;

  const [open, setOpen] = useState(false);
  const [email, setEmail] = useState('');
  const [role, setRole] = useState<InvitePayload['role']>('agency_member');
  const [clientId, setClientId] = useState('');
  const [result, setResult] = useState<InviteResult | null>(null);
  const [copied, setCopied] = useState(false);

  const membersQuery = useQuery({
    queryKey: ['members', agencyId],
    queryFn: async () => (await teamApi.members(agencyId)).data as TeamMember[],
  });
  const invitationsQuery = useQuery({
    queryKey: ['invitations', agencyId],
    queryFn: async () => (await teamApi.invitations(agencyId)).data as Invitation[],
  });
  const clientsQuery = useQuery({
    queryKey: ['clients', agencyId],
    queryFn: async () => (await clientsApi.list(agencyId)).data as Client[],
  });

  const invite = useMutation({
    mutationFn: () =>
      teamApi.invite(agencyId, {
        email,
        role,
        ...(role === 'client_user' ? { client_id: clientId } : {}),
      }),
    onSuccess: (response) => {
      setResult(response.data as InviteResult);
      queryClient.invalidateQueries({ queryKey: ['invitations', agencyId] });
    },
  });

  const revoke = useMutation({
    mutationFn: (invitationId: string) => teamApi.revoke(agencyId, invitationId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['invitations', agencyId] }),
  });

  const resetInviteModal = () => {
    setOpen(false);
    setEmail('');
    setRole('agency_member');
    setClientId('');
    setResult(null);
    setCopied(false);
  };

  const copyToken = async () => {
    if (!result) return;
    await navigator.clipboard.writeText(result.token);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  return (
    <>
      <PageHeading
        eyebrow="People & permissions"
        title="Team & access"
        description="Invite collaborators and manage who can access this agency."
        action={
          <button
            className="btn primary"
            onClick={() => {
              resetInviteModal();
              setOpen(true);
            }}
          >
            <UserPlus size={17} /> Invite someone
          </button>
        }
      />

      <section className="panel table-panel">
        <div className="panel-heading padded">
          <div>
            <h3>Agency members</h3>
            <p className="muted">People with staff access to this workspace</p>
          </div>
          <Chip tone="soft">{membersQuery.data?.length ?? 0} members</Chip>
        </div>
        {membersQuery.isError && <ErrorPanel error={membersQuery.error} />}
        {membersQuery.isLoading ? (
          <SkeletonRows rows={3} />
        ) : (
          <div className="data-table cols-4">
            <div className="table-head">
              <span>Member</span>
              <span>Email</span>
              <span>Role</span>
              <span>Joined</span>
            </div>
            {membersQuery.data?.map((member) => (
              <div className="table-row" key={member.user_id}>
                <div className="member-cell">
                  <Avatar name={member.name} size="sm" />
                  <b>{member.name}</b>
                </div>
                <span>{member.email}</span>
                <span className={member.role === 'agency_admin' ? 'chip brand' : 'chip soft'}>
                  {roleLabel(member.role)}
                </span>
                <span>{member.joined_at ? formatDate(member.joined_at) : '—'}</span>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="panel table-panel mt-6">
        <div className="panel-heading padded">
          <div>
            <h3>Invitations</h3>
            <p className="muted">
              Resending to a pending address is blocked, so invitations never duplicate.
            </p>
          </div>
        </div>
        {invitationsQuery.isError && <ErrorPanel error={invitationsQuery.error} />}
        {invitationsQuery.isLoading ? (
          <SkeletonRows rows={3} />
        ) : invitationsQuery.data?.length ? (
          <div className="data-table cols-4">
            <div className="table-head">
              <span>Email</span>
              <span>Role</span>
              <span>Status</span>
              <span>Action</span>
            </div>
            {invitationsQuery.data.map((invitation) => (
              <div className="table-row" key={invitation.id}>
                <b>{invitation.email}</b>
                <span>{roleLabel(invitation.role)}</span>
                <span
                  className={
                    invitation.status === 'accepted'
                      ? 'chip green'
                      : invitation.status === 'pending'
                        ? 'chip amber'
                        : 'chip soft'
                  }
                >
                  {invitation.status}
                </span>
                <span>
                  {invitation.status === 'pending' ? (
                    <button
                      className="mini-action request"
                      onClick={() => revoke.mutate(invitation.id)}
                      disabled={revoke.isPending}
                    >
                      Revoke
                    </button>
                  ) : (
                    '—'
                  )}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <div className="padded muted small">No invitations have been sent yet.</div>
        )}
      </section>

      {open && (
        <Modal
          title="Invite to AgencyDesk"
          subtitle="The recipient accepts with a one-time token."
          onClose={resetInviteModal}
        >
          {result ? (
            <div className="form-stack">
              <div className="alert success">
                <Mail size={16} /> Invitation created for {result.invitation.email}.
              </div>
              <p className="muted small">
                Share this invitation token securely. The recipient accepts it at the
                invitation screen.
              </p>
              <div className="token-box">
                <code>{result.token}</code>
                <button className="btn secondary" onClick={copyToken}>
                  <Copy size={14} /> {copied ? 'Copied' : 'Copy'}
                </button>
              </div>
              <button className="btn primary full" onClick={resetInviteModal}>
                Done
              </button>
            </div>
          ) : (
            <form
              className="form-stack"
              onSubmit={(event) => {
                event.preventDefault();
                invite.mutate();
              }}
            >
              {invite.isError && <ErrorPanel error={invite.error} />}
              <label>
                Email address
                <input
                  type="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  required
                  placeholder="person@company.com"
                />
              </label>
              <label>
                Access role
                <select
                  value={role}
                  onChange={(event) => setRole(event.target.value as InvitePayload['role'])}
                >
                  <option value="agency_member">Agency member — assigned projects</option>
                  <option value="agency_admin">Agency admin — full access</option>
                  <option value="client_user">Client user — portal access</option>
                </select>
              </label>
              {role === 'client_user' && (
                <label>
                  Client organization
                  <select
                    value={clientId}
                    onChange={(event) => setClientId(event.target.value)}
                    required
                  >
                    <option value="">Select client</option>
                    {clientsQuery.data?.map((client) => (
                      <option key={client.id} value={client.id}>
                        {client.name}
                      </option>
                    ))}
                  </select>
                </label>
              )}
              <div className="modal-actions">
                <button type="button" className="btn secondary" onClick={resetInviteModal}>
                  Cancel
                </button>
                <button
                  className="btn primary"
                  disabled={invite.isPending || (role === 'client_user' && !clientId)}
                >
                  {invite.isPending ? 'Creating…' : 'Create invitation'}
                </button>
              </div>
            </form>
          )}
        </Modal>
      )}
    </>
  );
}
