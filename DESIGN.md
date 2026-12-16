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
repository function takes `agency_id` as a required argument and filters on it,
and the `agency_id` always comes from the **authenticated request context**, not
from the client. Routers expose resources under tenant-scoped paths
(`/agencies/{agency_id}/...`), and the authorization step verifies the caller
actually belongs to that agency (membership row, or a client contact) before any
query runs. Guessing another tenant's ID therefore returns 404 — the row simply
isn't visible in that scope. `tests/test_isolation.py` asserts this for reads and
writes across two seeded agencies.

## How a client is blocked from internal content

`tasks`, `comments` and `files` each carry a `visibility` column constrained by
a `CHECK` to `('internal','client_visible')`. A `client_user`'s role is resolved
from their `client_contacts` membership, and every read path filters on it —
**not just the main board**. The repository layer applies
`visibility = 'client_visible'` for clients in the task list, the dashboard
counts, the comment query and the file query, and the service layer re-checks
per-object visibility on single-object reads (e.g. downloading a file,
posting/reading a comment) so those paths can't be reached by ID. Clients can
comment and approve files, but task status/priority/assignee and all time
tracking are staff-only.

## How identity supports one person across two agencies

Identity and role are separated. A `users` row is a single global identity keyed
by unique email and holds only credentials. Roles are *grants*: `agency_memberships
(agency_id, user_id, role)` for staff and `client_contacts (agency_id, client_id,
user_id)` for clients — both unique on `(agency_id, user_id)`. The same email can
therefore be an `agency_member` at one agency and a `client_user` at another, as
the seeded `pat@dual.test` demonstrates. Login returns a token for the *person*;
`GET /auth/me` returns all of their workspace grants, and a workspace-scoped token
is minted per active workspace. There is no single "role" field on the user.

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
