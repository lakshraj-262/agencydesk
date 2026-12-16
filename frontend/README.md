# AgencyDesk frontend

React + TypeScript + Vite frontend for the AgencyDesk FastAPI API.

## Requirements
- Node.js 20.19+ or 22.12+
- npm 10+
- AgencyDesk backend running locally at `http://127.0.0.1:8000`

## Setup

```bash
cp .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173`.

The backend CORS setting should include `http://localhost:5173` in `FRONTEND_ORIGINS` (the supplied backend patch defaults to this origin). Restart FastAPI after changing `.env`.

## Production build

```bash
npm run build
npm run preview
```

Set `VITE_API_BASE_URL` to the deployed API's `/api/v1` URL when building for a non-local environment. The backend `FRONTEND_ORIGINS` must include the frontend origin.

## Implemented areas
- Login, access/refresh token rotation, logout, current-user workspace discovery and workspace selection.
- Role-aware navigation for agency admins, agency members and client users.
- Dashboard metrics and task-progress chart.
- Projects and task boards; task status changes for staff.
- Task comments, staff time entries, file upload/download and client file review.
- Client management and agency invitations/member listing.
- Responsive sidebar, light/dark appearance preference.

## Notes
- API access is always enforced by the backend; hiding controls in the UI is not a security boundary.
- Client workspaces do not render time entries or staff-only task controls.
- The API currently has no endpoints for editing/deleting projects or clients, editing user profiles, or deleting files, so the UI does not expose those actions.
- Access and refresh tokens are held in `sessionStorage` for the current browser tab session. For production, consider moving refresh-token handling to secure, HttpOnly cookies.
