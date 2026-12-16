# AgencyDesk — Design Notes

AgencyDesk is a multi-tenant platform where one deployment serves many agencies.
The two things this design optimizes for are **tenant isolation** and **client
visibility**, and both are enforced below the HTTP layer so a missing check in a
route handler cannot leak data.

## How the schema enforces tenant isolation

Every tenant-owned table (`clients`, `projects`, `project_members`, `tasks`,
`comments`, `files`, `time_entries`, `invitations`, `client_contacts`,
`agency_memberships`) carries a non-null `agency_id` foreign key to `agencies`.
Agency-owned rows reference their parents through **composite foreign keys that
include `agency_id`** (e.g. a task's `(agency_id, project_id)` must match the
project's `(agency_id, project_id)`), so the database itself refuses to attach a
row to another tenant's parent.

On top of that, isolation is structural in the data-access layer: every
repository function takes `agency_id` as a required argument and filters on it.
The caller's identity comes from the authenticated session, while `agency_id`
is a path parameter that is authorized against that user's agency membership or
client-contact grant before tenant data is queried. Routers expose resources
under tenant-scoped paths (for example `/tasks/{agency_id}/{project_id}`), so
guessing another tenant's ID returns 404 or 403 — the row simply isn't visible
in that scope. `tests/test_isolation.py` asserts this for reads and writes
across two seeded agencies.

## How a client is blocked from internal content

`tasks`, `comments` and `files` each carry a `visibility` column constrained by
a `CHECK` to `('internal','client_visible')`. A `client_user`'s role is resolved
from their `client_contacts` membership, and every read path filters on it —
**not just the main board**. Dashboard, comment and file repositories apply
`visibility = 'client_visible'` for clients, while the task service filters the
project task list and the service layer re-checks per-object visibility on
single-object reads (e.g. downloading a file, posting/reading a comment) so
those paths can't be reached by ID. Clients can comment and approve files, but
task status/priority/assignee, file uploads and all time tracking are staff-only.

## How identity supports one person across two agencies

Identity and role are separated. A `users` row is a single global identity keyed
by unique email and holds only credentials. Roles are *grants*: `agency_memberships
(agency_id, user_id, role)` for staff, unique on `(agency_id, user_id)`, and
`client_contacts (agency_id, client_id, user_id)` for clients, unique on
`(client_id, user_id)` so one person can cover multiple clients. The same email can
therefore be an `agency_member` at one agency and a `client_user` at another —
or a `client_user` for clients in two agencies, as the seeded accounts
demonstrate. Login returns a token for the *person*; `GET /auth/me` returns all
of their workspace grants. The client then selects a workspace, and every API
request carries the selected `agency_id`, so authorization is resolved per
request from that agency's membership or client-contact grant rather than from a
single global role. There is no single "role" field on the user.

## Edge case I'm proud of

**Removing a team member mid-task.** Deleting a `project_members` row would leave
tasks pointing at an assignee who is no longer on the project. Instead of
cascading deletes (which would destroy work history), `unassign_member_tasks()`
sets `assignee_id = NULL` on that member's tasks *within that project only*, in
the same transaction that removes the membership. Tasks, comments and time
entries survive with their history intact, and the work is clearly surfaced as
unassigned. Invite races are handled similarly: **partial unique indexes**
(`uq_pending_staff_invitation`, `uq_pending_client_invitation` — unique on
`(agency_id, lower(email), role/client_id) WHERE status = 'pending'`) make a
re-sent invite collide rather than duplicate, and accepting an invite takes a
`SELECT ... FOR UPDATE` lock so two concurrent accepts resolve to one account.
