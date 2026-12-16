"""Tenant-isolation and client-visibility tests for AgencyDesk.

These are integration tests that exercise the real FastAPI app against the
configured PostgreSQL database through HTTP (via ``TestClient``). They rely on
the demo dataset produced by ``seed.py``.

Run:

    python seed.py          # once, to create the demo tenants
    pytest -v               # from the backend/ directory

Every demo account uses the password ``AgencyDesk#2026``.
"""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app

PASSWORD = "AgencyDesk#2026"

client = TestClient(app)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def login(email: str) -> dict:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 200, (
        f"Login failed for {email}: {response.text}. "
        "Did you run `python seed.py`?"
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def me(headers: dict) -> dict:
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def agency_id(headers: dict, agency_name: str) -> str:
    profile = me(headers)
    for membership in (
        profile["agency_memberships"] + profile["client_memberships"]
    ):
        if membership["agency_name"] == agency_name:
            return membership["agency_id"]
    raise AssertionError(f"{agency_name} not found for this user")


def user_id(headers: dict) -> str:
    return me(headers)["id"]


def projects(headers: dict, aid: str) -> list:
    response = client.get(f"/api/v1/projects/{aid}", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def project_id(headers: dict, aid: str, name: str) -> str:
    for project in projects(headers, aid):
        if project["name"] == name:
            return project["id"]
    raise AssertionError(f"Project {name} not visible to this user")


def tasks(headers: dict, aid: str, pid: str):
    return client.get(f"/api/v1/tasks/{aid}/{pid}", headers=headers)


def linus_headers() -> dict:
    """Brightside's admin, for tests that only need Brightside ids."""
    return login("linus@brightside.test")


def task_by_title(headers: dict, aid: str, pid: str, title: str) -> dict:
    response = tasks(headers, aid, pid)
    assert response.status_code == 200, response.text
    for task in response.json():
        if task["title"] == title:
            return task
    raise AssertionError(f"Task {title} not visible")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def ada():
    return login("ada@northwind.test")


@pytest.fixture(scope="module")
def grace():
    return login("grace@northwind.test")


@pytest.fixture(scope="module")
def pat():
    return login("pat@dual.test")


@pytest.fixture(scope="module")
def carol():
    return login("carol@acme.test")


@pytest.fixture(scope="module")
def linus():
    return login("linus@brightside.test")


@pytest.fixture(scope="module")
def mika():
    return login("mika@brightside.test")


@pytest.fixture(scope="module")
def dana():
    return login("dana@globex.test")


@pytest.fixture(scope="module")
def sam():
    return login("sam@dualclients.test")


# ---------------------------------------------------------------------------
# Cross-tenant isolation
# ---------------------------------------------------------------------------
def test_cross_tenant_tasks_are_forbidden(ada):
    """Northwind admin must not read Brightside's project tasks."""
    brightside = agency_id(linus_headers(), "Brightside Studio")
    mobile = project_id(linus_headers(), brightside, "Mobile App Build")

    # Wrong agency_id with a foreign project_id -> project not found.
    northwind = agency_id(ada, "Northwind Digital")
    response = tasks(ada, northwind, mobile)
    assert response.status_code == 404, response.text

    # Right agency_id (someone else's) but no membership -> access denied.
    response = tasks(ada, brightside, mobile)
    assert response.status_code == 403, response.text


def test_cross_tenant_project_list_never_leaks(ada):
    brightside = agency_id(linus_headers(), "Brightside Studio")
    listing = projects(ada, brightside)
    assert listing == []


def test_guessing_ids_across_tenant_is_blocked(grace):
    """A plain member guessing a foreign project id gets nothing."""
    brightside = agency_id(linus_headers(), "Brightside Studio")
    mobile = project_id(linus_headers(), brightside, "Mobile App Build")
    response = tasks(grace, brightside, mobile)
    assert response.status_code == 403, response.text


# ---------------------------------------------------------------------------
# Client visibility
# ---------------------------------------------------------------------------
def test_client_sees_only_client_visible_tasks(carol):
    aid = agency_id(carol, "Northwind Digital")
    pid = project_id(carol, aid, "Website Redesign")
    listing = tasks(carol, aid, pid)
    assert listing.status_code == 200, listing.text

    payload = listing.json()
    assert payload, "Client should see at least one client-visible task"
    assert all(task["visibility"] == "client_visible" for task in payload)
    titles = {task["title"] for task in payload}
    assert "Internal SEO keyword research" not in titles
    assert "Set up staging environment" not in titles


def test_client_cannot_create_or_update_tasks(carol):
    aid = agency_id(carol, "Northwind Digital")
    pid = project_id(carol, aid, "Website Redesign")

    create = client.post(
        f"/api/v1/tasks/{aid}/{pid}",
        headers=carol,
        json={"title": "Client should not create this"},
    )
    assert create.status_code == 403, create.text

    wire = task_by_title(carol, aid, pid, "Wireframes for homepage")
    update = client.patch(
        f"/api/v1/tasks/{aid}/{pid}/{wire['id']}",
        headers=carol,
        json={"status": "completed"},
    )
    assert update.status_code == 403, update.text


def test_client_cannot_read_internal_task_comments(ada, carol):
    aid = agency_id(ada, "Northwind Digital")
    pid = project_id(ada, aid, "Website Redesign")
    internal = task_by_title(ada, aid, pid, "Internal SEO keyword research")

    response = client.get(
        f"/api/v1/comments/{aid}/{pid}/{internal['id']}",
        headers=carol,
    )
    assert response.status_code == 404, response.text


def test_client_comment_view_hides_internal(ada, carol):
    aid = agency_id(ada, "Northwind Digital")
    pid = project_id(ada, aid, "Website Redesign")
    wire = task_by_title(ada, aid, pid, "Wireframes for homepage")

    staff_view = client.get(
        f"/api/v1/comments/{aid}/{pid}/{wire['id']}", headers=ada
    ).json()
    client_view = client.get(
        f"/api/v1/comments/{aid}/{pid}/{wire['id']}", headers=carol
    ).json()

    assert any(c["visibility"] == "internal" for c in staff_view)
    assert all(c["visibility"] == "client_visible" for c in client_view)
    assert len(client_view) < len(staff_view)

    # The author's name is exposed so the UI can render a real conversation.
    assert all(c["author_name"] for c in client_view)


def test_client_dashboard_hides_internal_and_time(carol):
    aid = agency_id(carol, "Northwind Digital")
    response = client.get(f"/api/v1/dashboard/{aid}", headers=carol)
    assert response.status_code == 200, response.text
    data = response.json()

    assert data["role"] == "client_user"
    assert data["total_hours"] is None
    assert data["total_minutes"] is None

    for project in data["projects"]:
        assert project["total_hours"] is None
        listing = tasks(carol, aid, project["project_id"]).json()
        expected = {
            "todo": 0, "in_progress": 0, "completed": 0,
        }
        for task in listing:
            expected[task["status"]] += 1
        assert project["task_counts"] == expected


def test_client_cannot_read_time_entries(carol):
    aid = agency_id(carol, "Northwind Digital")
    pid = project_id(carol, aid, "Website Redesign")
    response = client.get(f"/api/v1/time-entries/{aid}/{pid}", headers=carol)
    assert response.status_code == 403, response.text


def test_client_cannot_access_another_agency(carol):
    brightside = agency_id(linus_headers(), "Brightside Studio")
    mobile = project_id(linus_headers(), brightside, "Mobile App Build")
    response = tasks(carol, brightside, mobile)
    assert response.status_code == 403, response.text

    dashboard = client.get(f"/api/v1/dashboard/{brightside}", headers=carol)
    assert dashboard.status_code == 403, dashboard.text


def test_client_file_paths_hide_internal_files(ada, carol):
    aid = agency_id(ada, "Northwind Digital")
    pid = project_id(ada, aid, "Website Redesign")
    wire = task_by_title(ada, aid, pid, "Wireframes for homepage")

    staff_files = client.get(
        f"/api/v1/files/{aid}/{pid}/{wire['id']}", headers=ada
    ).json()
    client_files = client.get(
        f"/api/v1/files/{aid}/{pid}/{wire['id']}", headers=carol
    ).json()

    internal_file = next(
        item for item in staff_files if item["visibility"] == "internal"
    )

    assert all(item["visibility"] == "client_visible" for item in client_files)
    assert internal_file["id"] not in {item["id"] for item in client_files}

    download = client.get(
        f"/api/v1/files/{aid}/{pid}/{wire['id']}/{internal_file['id']}/download",
        headers=carol,
    )
    assert download.status_code == 404, download.text

    review = client.post(
        f"/api/v1/files/{aid}/{pid}/{wire['id']}/{internal_file['id']}/review",
        headers=carol,
        json={"status": "approved"},
    )
    assert review.status_code == 404, review.text

    upload = client.post(
        f"/api/v1/files/{aid}/{pid}/{wire['id']}",
        headers=carol,
        files={
            "uploaded_file": (
                "client-upload.txt",
                b"Clients cannot upload files.",
                "text/plain",
            )
        },
        data={"visibility": "client_visible"},
    )
    assert upload.status_code == 403, upload.text


def test_client_can_review_client_visible_file(ada, carol):
    aid = agency_id(ada, "Northwind Digital")
    pid = project_id(ada, aid, "Website Redesign")
    wire = task_by_title(ada, aid, pid, "Wireframes for homepage")
    file_name = f"client-review-{uuid4().hex[:8]}.txt"

    upload = client.post(
        f"/api/v1/files/{aid}/{pid}/{wire['id']}",
        headers=ada,
        files={
            "uploaded_file": (file_name, b"Please review this file.", "text/plain")
        },
        data={"visibility": "client_visible"},
    )
    assert upload.status_code == 201, upload.text
    file_id = upload.json()["id"]

    visible_files = client.get(
        f"/api/v1/files/{aid}/{pid}/{wire['id']}", headers=carol
    ).json()
    assert any(item["id"] == file_id for item in visible_files)

    review = client.post(
        f"/api/v1/files/{aid}/{pid}/{wire['id']}/{file_id}/review",
        headers=carol,
        json={"status": "approved", "note": "Approved in the portal"},
    )
    assert review.status_code == 200, review.text
    assert review.json()["approval_status"] == "approved"

    staff_review = client.post(
        f"/api/v1/files/{aid}/{pid}/{wire['id']}/{file_id}/review",
        headers=ada,
        json={"status": "needs_changes"},
    )
    assert staff_review.status_code == 403, staff_review.text

    reviews = client.get(
        f"/api/v1/files/{aid}/{pid}/{wire['id']}/{file_id}/reviews",
        headers=carol,
    )
    assert reviews.status_code == 200, reviews.text
    assert any(item["status"] == "approved" for item in reviews.json())


# ---------------------------------------------------------------------------
# Assigned-project scoping for agency members
# ---------------------------------------------------------------------------
def test_member_only_sees_assigned_projects(pat, ada):
    aid = agency_id(ada, "Northwind Digital")
    names = {p["name"] for p in projects(pat, aid)}
    assert names == {"Website Redesign"}


def test_member_cannot_read_unassigned_project_tasks(pat, ada):
    aid = agency_id(ada, "Northwind Digital")
    brand = project_id(ada, aid, "Brand Identity System")
    response = tasks(pat, aid, brand)
    assert response.status_code == 403, response.text


def test_member_can_read_internal_tasks_in_assigned_project(pat, ada):
    aid = agency_id(ada, "Northwind Digital")
    pid = project_id(ada, aid, "Website Redesign")
    listing = tasks(pat, aid, pid).json()
    assert any(task["visibility"] == "internal" for task in listing)


# ---------------------------------------------------------------------------
# One person, two agencies
# ---------------------------------------------------------------------------
def test_one_email_two_agencies(pat):
    profile = me(pat)
    agency_names = {
        m["agency_name"] for m in profile["agency_memberships"]
    }
    client_names = {
        m["agency_name"] for m in profile["client_memberships"]
    }
    assert "Northwind Digital" in agency_names  # staff here
    assert "Brightside Studio" in client_names  # client there


def test_same_email_can_be_client_for_two_agencies(sam):
    profile = me(sam)
    client_workspaces = {
        (membership["agency_name"], membership["client_name"])
        for membership in profile["client_memberships"]
    }

    assert ("Northwind Digital", "Acme Corp") in client_workspaces
    assert ("Brightside Studio", "Globex") in client_workspaces

    for agency_name, project_name in (
        ("Northwind Digital", "Website Redesign"),
        ("Brightside Studio", "Mobile App Build"),
    ):
        aid = agency_id(sam, agency_name)
        pid = project_id(sam, aid, project_name)
        listing = tasks(sam, aid, pid)

        assert listing.status_code == 200, listing.text
        assert listing.json()
        assert all(
            task["visibility"] == "client_visible"
            for task in listing.json()
        )


def test_dual_role_client_side_is_restricted(pat, linus):
    brightside = agency_id(linus, "Brightside Studio")
    mobile = project_id(linus, brightside, "Mobile App Build")

    listing = tasks(pat, brightside, mobile).json()
    assert listing
    # At Brightside, Pat is a client: internal work stays hidden.
    assert all(task["visibility"] == "client_visible" for task in listing)


# ---------------------------------------------------------------------------
# Invite races
# ---------------------------------------------------------------------------
def test_resending_invite_does_not_duplicate(linus):
    brightside = agency_id(linus, "Brightside Studio")
    email = f"race-{uuid4().hex[:10]}@brightside.dev"
    payload = {"email": email, "role": "agency_member"}

    first = client.post(
        f"/api/v1/invitations/{brightside}/create",
        headers=linus,
        json=payload,
    )
    assert first.status_code == 200, first.text

    second = client.post(
        f"/api/v1/invitations/{brightside}/create",
        headers=linus,
        json=payload,
    )
    assert second.status_code == 400, second.text
    assert "pending" in second.json()["detail"].lower()


def test_accepting_invite_twice_creates_one_account(linus):
    brightside = agency_id(linus, "Brightside Studio")
    email = f"accept-{uuid4().hex[:10]}@brightside.dev"

    created = client.post(
        f"/api/v1/invitations/{brightside}/create",
        headers=linus,
        json={"email": email, "role": "agency_member"},
    )
    assert created.status_code == 200, created.text
    token = created.json()["token"]

    body = {"token": token, "name": "Race Tester", "password": PASSWORD}

    first = client.post("/api/v1/invitations/accept", json=body)
    assert first.status_code == 200, first.text

    second = client.post("/api/v1/invitations/accept", json=body)
    assert second.status_code == 400, second.text

    # Exactly one account should exist for that email.
    login_attempt = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": PASSWORD},
    )
    assert login_attempt.status_code == 200


# ---------------------------------------------------------------------------
# Removing a team member mid-task
# ---------------------------------------------------------------------------
def test_removing_member_unassigns_their_tasks(linus, mika):
    brightside = agency_id(linus, "Brightside Studio")
    mobile = project_id(linus, brightside, "Mobile App Build")
    mika_id = user_id(mika)

    members = client.get(
        f"/api/v1/projects/{brightside}/{mobile}/members", headers=linus
    ).json()

    if not any(m["user_id"] == mika_id for m in members):
        added = client.post(
            f"/api/v1/projects/{brightside}/{mobile}/members/{mika_id}",
            headers=linus,
        )
        assert added.status_code == 200, added.text

    # Guarantee some work is assigned to Mika, so the test is repeatable.
    listing = tasks(linus, brightside, mobile).json()
    target = next(
        t for t in listing if t["assignee_id"] is None
    )
    assigned = client.patch(
        f"/api/v1/tasks/{brightside}/{mobile}/{target['id']}",
        headers=linus,
        json={"assignee_id": mika_id},
    )
    assert assigned.status_code == 200, assigned.text

    before = tasks(linus, brightside, mobile).json()
    assigned_titles = {
        t["title"] for t in before if t["assignee_id"] == mika_id
    }
    assert assigned_titles, "Expected at least one task assigned to Mika"

    removed = client.delete(
        f"/api/v1/projects/{brightside}/{mobile}/members/{mika_id}",
        headers=linus,
    )
    assert removed.status_code == 200, removed.text

    after = tasks(linus, brightside, mobile).json()
    for task in after:
        if task["title"] in assigned_titles:
            assert task["assignee_id"] is None
            assert task["assignee_name"] is None

    # The removed member loses access to the project.
    denied = tasks(mika, brightside, mobile)
    assert denied.status_code == 403, denied.text

    # Restore membership so the suite stays repeatable.
    client.post(
        f"/api/v1/projects/{brightside}/{mobile}/members/{mika_id}",
        headers=linus,
    )
