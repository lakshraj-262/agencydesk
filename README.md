# AgencyDesk

Multi-tenant client & project management platform for agency–client work.
One deployment serves many agencies; each agency only ever sees its own data,
and each agency's clients get a scoped portal to follow their own work.

**Stack:** React + TypeScript (Vite) · FastAPI + SQLAlchemy 2 · PostgreSQL.

---

## Run it (under 10 minutes)

### Prerequisites
- Docker (for PostgreSQL) — or any PostgreSQL 15+ instance
- Python 3.11+
- Node.js 20.19+ / 22.12+ and npm 10+

### 1. Start PostgreSQL

```bash
docker run -d --name agencydesk-db \
  -e POSTGRES_USER=agencydesk_user \
  -e POSTGRES_PASSWORD=agencydesk_dev_2026 \
  -e POSTGRES_DB=agencydesk \
  -p 5433:5432 postgres:17
```

(Already running it? `docker start agencydesk-db`.)

### 2. Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env                # defaults already match the docker DB above
alembic upgrade head                # create the schema
python3 seed.py                     # seed 2 agencies + demo data (idempotent)

uvicorn app.main:app --reload       # http://127.0.0.1:8000  (docs at /docs)
```

`backend/.env` ships with a working local `DATABASE_URL` (port **5433**),
`JWT_SECRET_KEY`, and `FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173`.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev                         # http://localhost:5173
```

`frontend/.env` points at the backend: `VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1`.

---

## Demo accounts

Every seeded account uses the password **`AgencyDesk#2026`**.
The login screen has one-click buttons for the first three.

| Email | Tenant | Role |
| --- | --- | --- |
| `ada@northwind.test` | Northwind Digital | agency_admin (full access) |
| `grace@northwind.test` | Northwind Digital | agency_member (assigned projects only) |
| `carol@acme.test` | Northwind Digital → Acme Corp | client_user |
| `pat@dual.test` | Northwind (member) **and** Brightside (client) | two tenants, two roles |
| `linus@brightside.test` | Brightside Studio | agency_admin |
| `mika@brightside.test` | Brightside Studio | agency_member |
| `dana@globex.test` | Brightside Studio → Globex | client_user |
| `sam@dualclients.test` | Northwind → Acme **and** Brightside → Globex | client_user in both agencies |

Seeded data includes a mix of **internal** and **client-visible** tasks, an
internal-only comment and file on client-visible work, time entries, and both
approved and pending client-visible files — so the access-control and approval
rules can be exercised by hand.

---

## Prove the access control

Integration tests run the real app against the seeded database:

```bash
cd backend
source venv/bin/activate
pytest -v
```

They assert, among other things: cross-tenant reads are 404 for outsiders,
client users never receive `internal` tasks/comments/files, clients can review
client-visible files but cannot upload or review internal files, invite resends
do not duplicate, double-accept creates only one account, and removing a project
member unassigns their tasks.

---

## Project layout

```
backend/
  app/
    api/v1/routes/     # HTTP layer (auth, invitations, clients, projects,
                       # project_members, tasks, comments, time_entries,
                       # files, dashboard, agency_members)
    services/          # business rules & authorization
    repositories/      # tenant-scoped SQL
    models/            # SQLAlchemy tables
    schemas/           # Pydantic request/response contracts
    core/              # config + security (JWT, argon2)
  migrations/          # Alembic
  seed.py              # idempotent demo data
  tests/test_isolation.py
frontend/
  src/
    api/               # typed API client
    components/        # AppShell, TaskDrawer, UI primitives
    pages/             # Login, Workspaces, Dashboard, Projects, Boards,
                       # Tasks, Clients, Team
    context/           # auth/session + theme
    lib/ types/        # helpers + shared types
```

See [DESIGN.md](./DESIGN.md) for how tenant isolation, client visibility and the
identity/edge-case decisions are enforced.
