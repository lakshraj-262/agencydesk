import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  ArrowDownToLine,
  Check,
  FileText,
  Lock,
  MessageSquare,
  Paperclip,
  Send,
  Users,
  X,
} from 'lucide-react';
import {
  commentsApi,
  filesApi,
  tasksApi,
  timeApi,
  type TaskPayload,
} from '../api';
import { messageOf } from '../api/client';
import { useApp } from '../context/AppContext';
import type {
  Comment,
  FileRecord,
  ProjectMember,
  Task,
  TaskPriority,
  TaskStatus,
  TimeEntry,
  Visibility,
} from '../types';
import {
  ApprovalPill,
  Avatar,
  ErrorPanel,
  PriorityTag,
  SkeletonRows,
  VisibilityTag,
} from './ui';
import {
  cx,
  dueMeta,
  formatDate,
  formatMinutes,
  relativeTime,
  statusLabel,
  visibilityLabel,
} from '../lib/format';

const STATUSES: TaskStatus[] = ['todo', 'in_progress', 'completed'];

export function TaskDrawer({
  task,
  projectId,
  members,
  onClose,
}: {
  task: Task;
  projectId: string;
  members: ProjectMember[];
  onClose: () => void;
}) {
  const { workspace, user } = useApp();
  const queryClient = useQueryClient();
  const agencyId = workspace!.agency_id;
  const isClient = workspace?.role === 'client_user';
  const isStaff = !isClient;

  const [comment, setComment] = useState('');
  const [commentVisibility, setCommentVisibility] = useState<Visibility>(
    isClient ? 'client_visible' : 'internal',
  );
  const [minutes, setMinutes] = useState('30');
  const [note, setNote] = useState('');
  const [entryDate, setEntryDate] = useState(new Date().toISOString().slice(0, 10));
  const [file, setFile] = useState<File | null>(null);
  const [fileVisibility, setFileVisibility] = useState<Visibility>('internal');
  const [reviewNote, setReviewNote] = useState('');

  const commentsQuery = useQuery({
    queryKey: ['comments', task.id],
    queryFn: async () =>
      (await commentsApi.list(agencyId, projectId, task.id)).data as Comment[],
  });
  const filesQuery = useQuery({
    queryKey: ['files', task.id],
    queryFn: async () =>
      (await filesApi.list(agencyId, projectId, task.id)).data as FileRecord[],
  });
  const timeQuery = useQuery({
    queryKey: ['time', projectId],
    queryFn: async () =>
      (await timeApi.list(agencyId, projectId)).data as TimeEntry[],
    enabled: isStaff,
  });

  const taskTimeEntries = (timeQuery.data ?? []).filter((entry) => entry.task_id === task.id);
  const taskMinutes = taskTimeEntries.reduce((sum, entry) => sum + entry.duration_minutes, 0);

  const updateTask = useMutation({
    mutationFn: (changes: TaskPayload) => tasksApi.update(agencyId, projectId, task.id, changes),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks', projectId] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
    },
  });

  const addComment = useMutation({
    mutationFn: () =>
      commentsApi.create(agencyId, projectId, task.id, {
        content: comment,
        visibility: commentVisibility,
      }),
    onSuccess: () => {
      setComment('');
      queryClient.invalidateQueries({ queryKey: ['comments', task.id] });
    },
  });

  const addTime = useMutation({
    mutationFn: () =>
      timeApi.create(agencyId, projectId, task.id, {
        duration_minutes: Number(minutes),
        note,
        entry_date: entryDate,
      }),
    onSuccess: () => {
      setNote('');
      queryClient.invalidateQueries({ queryKey: ['time', projectId] });
      queryClient.invalidateQueries({ queryKey: ['time-summary', projectId] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
    },
  });

  const upload = useMutation({
    mutationFn: () => filesApi.upload(agencyId, projectId, task.id, file!, fileVisibility),
    onSuccess: () => {
      setFile(null);
      queryClient.invalidateQueries({ queryKey: ['files', task.id] });
    },
  });

  const review = useMutation({
    mutationFn: ({
      fileId,
      status,
    }: {
      fileId: string;
      status: 'approved' | 'needs_changes';
    }) =>
      filesApi.review(agencyId, projectId, task.id, fileId, {
        status,
        note: reviewNote || undefined,
      }),
    onSuccess: () => {
      setReviewNote('');
      queryClient.invalidateQueries({ queryKey: ['files', task.id] });
    },
  });

  const download = async (record: FileRecord) => {
    const response = await filesApi.download(agencyId, projectId, task.id, record.id);
    const url = URL.createObjectURL(response.data as Blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = record.file_name;
    link.click();
    URL.revokeObjectURL(url);
  };

  const due = dueMeta(task.due_date);

  return (
    <div
      className="modal-backdrop task-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <div className="task-modal">
        <div className="task-modal-head">
          <div className="task-modal-title">
            <div className="task-modal-tags">
              <PriorityTag priority={task.priority} />
              <VisibilityTag visibility={task.visibility} />
            </div>
            <h2>{task.title}</h2>
            <p className="muted small">
              {task.visibility === 'client_visible'
                ? 'Visible to the client'
                : 'Internal task — hidden from clients'}
            </p>
          </div>
          <button className="icon-btn" onClick={onClose} aria-label="Close">
            <X size={20} />
          </button>
        </div>

        <div className="task-modal-content">
          <section className="task-detail-main">
            <div className="detail-block">
              <h4>Description</h4>
              <p>{task.description || 'No description provided yet.'}</p>
            </div>

            <div className="detail-block">
              <div className="section-title">
                <h4>
                  <MessageSquare size={14} /> Conversation
                </h4>
                <span className="muted small">{commentsQuery.data?.length ?? 0} comments</span>
              </div>
              {commentsQuery.isLoading ? (
                <SkeletonRows rows={2} />
              ) : commentsQuery.data?.length ? (
                <div className="comment-list">
                  {commentsQuery.data.map((item) => (
                    <div className="comment" key={item.id}>
                      <Avatar name={item.author_name} size="sm" />
                      <div className="comment-body">
                        <div className="comment-meta">
                          <b>
                            {item.user_id === user?.id ? 'You' : item.author_name || 'Member'}
                          </b>
                          <small>{relativeTime(item.created_at)}</small>
                          {item.visibility === 'internal' ? (
                            <span className="comment-scope internal">
                              <Lock size={10} /> Internal
                            </span>
                          ) : (
                            <span className="comment-scope shared">
                              <Users size={10} /> Client visible
                            </span>
                          )}
                        </div>
                        <p>{item.content}</p>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="muted small">No comments yet. Start the conversation.</p>
              )}

              <form
                className="comment-compose"
                onSubmit={(event) => {
                  event.preventDefault();
                  addComment.mutate();
                }}
              >
                <input
                  value={comment}
                  onChange={(event) => setComment(event.target.value)}
                  placeholder={
                    isClient ? 'Write a comment for the agency…' : 'Write a comment…'
                  }
                  required
                />
                {isStaff && (
                  <select
                    value={commentVisibility}
                    onChange={(event) => setCommentVisibility(event.target.value as Visibility)}
                    title="Who can see this comment?"
                  >
                    <option value="internal">Internal</option>
                    <option value="client_visible">Client visible</option>
                  </select>
                )}
                <button className="btn primary square" disabled={addComment.isPending}>
                  <Send size={16} />
                </button>
              </form>
              {addComment.isError && <ErrorPanel error={addComment.error} />}
            </div>

            <div className="detail-block">
              <div className="section-title">
                <h4>
                  <FileText size={14} /> Files &amp; approvals
                </h4>
                <span className="muted small">{filesQuery.data?.length ?? 0} files</span>
              </div>

              {filesQuery.data?.map((record) => (
                <div className="file-row" key={record.id}>
                  <span className="file-icon">
                    <FileText size={17} />
                  </span>
                  <div className="file-info">
                    <b>{record.file_name}</b>
                    <small>
                      {visibilityLabel(record.visibility)} · uploaded {relativeTime(record.created_at)}
                    </small>
                  </div>
                  <ApprovalPill status={record.approval_status} />
                  <button
                    className="icon-btn"
                    onClick={() => download(record)}
                    title="Download"
                  >
                    <ArrowDownToLine size={17} />
                  </button>
                  {isClient && record.visibility === 'client_visible' && (
                    <div className="review-actions">
                      <button
                        className="mini-action approve"
                        onClick={() => review.mutate({ fileId: record.id, status: 'approved' })}
                        disabled={review.isPending}
                      >
                        <Check size={13} /> Approve
                      </button>
                      <button
                        className="mini-action request"
                        onClick={() =>
                          review.mutate({ fileId: record.id, status: 'needs_changes' })
                        }
                        disabled={review.isPending}
                      >
                        Request changes
                      </button>
                    </div>
                  )}
                </div>
              ))}

              {!filesQuery.isLoading && !filesQuery.data?.length && (
                <p className="muted small">No files attached yet.</p>
              )}

              {isClient && filesQuery.data?.some((record) => record.visibility === 'client_visible') && (
                <input
                  className="review-note"
                  value={reviewNote}
                  onChange={(event) => setReviewNote(event.target.value)}
                  placeholder="Optional note for your review…"
                />
              )}

              {isStaff && (
                <form
                  className="upload-row"
                  onSubmit={(event) => {
                    event.preventDefault();
                    if (file) upload.mutate();
                  }}
                >
                  <input
                    type="file"
                    onChange={(event) => setFile(event.target.files?.[0] ?? null)}
                  />
                  <select
                    value={fileVisibility}
                    onChange={(event) => setFileVisibility(event.target.value as Visibility)}
                  >
                    <option value="internal">Internal</option>
                    <option value="client_visible">Client visible</option>
                  </select>
                  <button className="btn secondary" disabled={!file || upload.isPending}>
                    <Paperclip size={15} /> Upload
                  </button>
                </form>
              )}
              {upload.isError && <ErrorPanel error={upload.error} />}
              {review.isError && <ErrorPanel error={review.error} />}
            </div>
          </section>

          <aside className="task-detail-side">
            <div className="detail-block">
              <h4>Task details</h4>
              {isStaff ? (
                <div className="detail-controls">
                  <div className="status-buttons">
                    {STATUSES.map((value) => (
                      <button
                        key={value}
                        className={cx('status-button', task.status === value && 'selected')}
                        onClick={() => updateTask.mutate({ status: value })}
                        disabled={updateTask.isPending}
                      >
                        {statusLabel(value)}
                      </button>
                    ))}
                  </div>
                  <label className="field">
                    <span>Priority</span>
                    <select
                      value={task.priority}
                      onChange={(event) =>
                        updateTask.mutate({ priority: event.target.value as TaskPriority })
                      }
                    >
                      <option value="low">Low</option>
                      <option value="medium">Medium</option>
                      <option value="high">High</option>
                    </select>
                  </label>
                  {members.length > 0 && (
                    <label className="field">
                      <span>Assignee</span>
                      <select
                        value={task.assignee_id ?? ''}
                        onChange={(event) =>
                          updateTask.mutate({ assignee_id: event.target.value || null })
                        }
                      >
                        <option value="">Unassigned</option>
                        {members.map((member) => (
                          <option key={member.user_id} value={member.user_id}>
                            {member.name}
                          </option>
                        ))}
                      </select>
                    </label>
                  )}
                  <label className="field">
                    <span>Due date</span>
                    <input
                      type="date"
                      value={task.due_date ?? ''}
                      onChange={(event) =>
                        updateTask.mutate({ due_date: event.target.value || null })
                      }
                    />
                  </label>
                  <label className="field">
                    <span>Visibility</span>
                    <select
                      value={task.visibility}
                      onChange={(event) =>
                        updateTask.mutate({ visibility: event.target.value as Visibility })
                      }
                    >
                      <option value="internal">Internal</option>
                      <option value="client_visible">Client visible</option>
                    </select>
                  </label>
                  {updateTask.isError && <ErrorPanel error={updateTask.error} />}
                </div>
              ) : (
                <div className="meta-list">
                  <div className="meta-line">
                    <span>Status</span>
                    <b>{statusLabel(task.status)}</b>
                  </div>
                  <div className="meta-line">
                    <span>Priority</span>
                    <b>{task.priority}</b>
                  </div>
                  <div className="meta-line">
                    <span>Assignee</span>
                    <b>{task.assignee_name || 'Unassigned'}</b>
                  </div>
                  <div className="meta-line">
                    <span>Due date</span>
                    <b className={cx('due-text', due.tone)}>{formatDate(task.due_date)}</b>
                  </div>
                </div>
              )}
            </div>

            {isStaff && (
              <div className="detail-block">
                <div className="section-title">
                  <h4>Time tracking</h4>
                  <span className="muted small">{formatMinutes(taskMinutes)} on this task</span>
                </div>
                <form
                  className="form-stack compact"
                  onSubmit={(event) => {
                    event.preventDefault();
                    addTime.mutate();
                  }}
                >
                  <div className="form-row">
                    <label>
                      Minutes
                      <input
                        type="number"
                        min="1"
                        value={minutes}
                        onChange={(event) => setMinutes(event.target.value)}
                        required
                      />
                    </label>
                    <label>
                      Date
                      <input
                        type="date"
                        value={entryDate}
                        onChange={(event) => setEntryDate(event.target.value)}
                        required
                      />
                    </label>
                  </div>
                  <label>
                    Note
                    <input
                      value={note}
                      onChange={(event) => setNote(event.target.value)}
                      placeholder="What did you work on?"
                    />
                  </label>
                  <button className="btn primary full" disabled={addTime.isPending}>
                    {addTime.isPending ? 'Saving…' : 'Log time'}
                  </button>
                </form>
                {addTime.isError && <ErrorPanel error={addTime.error} />}
                {taskTimeEntries.length > 0 && (
                  <div className="time-list">
                    {taskTimeEntries.map((entry) => (
                      <div key={entry.id}>
                        <b>{formatMinutes(entry.duration_minutes)}</b>
                        <small>
                          {formatDate(entry.entry_date)}
                          {entry.note ? ` · ${entry.note}` : ''}
                        </small>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </aside>
        </div>
      </div>
    </div>
  );
}
