"""Idempotent demo seed for AgencyDesk.

Run with:

    python seed.py

The script is additive: it only creates rows that are missing and never
updates or deletes existing data, so it is safe to run repeatedly against a
development database. It provisions two isolated agencies (tenants), users who
span agency and client roles across tenants, a mix of internal/client-visible
tasks, comments, time entries and file approvals.

Every demo account uses the same password: ``AgencyDesk#2026``.
"""

from datetime import date, datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import (
    generate_invitation_token,
    hash_invitation_token,
    hash_password,
)
from app.database.connection import engine
from app.models.agency import Agency
from app.models.agency_membership import AgencyMembership
from app.models.client import Client
from app.models.client_contact import ClientContact
from app.models.comment import Comment
from app.models.file import File
from app.models.file_approval_history import FileApprovalHistory
from app.models.invitation import Invitation
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.task import Task
from app.models.time_entry import TimeEntry
from app.models.user import User
from app.services.file_storage import save_file

DEMO_PASSWORD = "AgencyDesk#2026"

TODAY = date.today()


def days_from_now(days: int) -> date:
    return TODAY + timedelta(days=days)


def get_or_create_agency(db: Session, name: str) -> Agency:
    agency = db.scalar(select(Agency).where(Agency.name == name))
    if agency is None:
        agency = Agency(name=name)
        db.add(agency)
        db.flush()
    return agency


def get_or_create_user(db: Session, name: str, email: str) -> User:
    email = email.lower()
    user = db.scalar(select(User).where(func.lower(User.email) == email))
    if user is None:
        user = User(
            name=name,
            email=email,
            password_hash=hash_password(DEMO_PASSWORD),
        )
        db.add(user)
        db.flush()
    return user


def get_or_create_membership(db: Session, agency_id, user_id, role: str):
    membership = db.scalar(
        select(AgencyMembership).where(
            AgencyMembership.agency_id == agency_id,
            AgencyMembership.user_id == user_id,
        )
    )
    if membership is None:
        membership = AgencyMembership(
            agency_id=agency_id, user_id=user_id, role=role
        )
        db.add(membership)
        db.flush()
    return membership


def get_or_create_client(db: Session, agency_id, name: str) -> Client:
    client = db.scalar(
        select(Client).where(
            Client.agency_id == agency_id,
            Client.name == name,
        )
    )
    if client is None:
        client = Client(agency_id=agency_id, name=name)
        db.add(client)
        db.flush()
    return client


def get_or_create_client_contact(db: Session, agency_id, client_id, user_id):
    contact = db.scalar(
        select(ClientContact).where(
            ClientContact.client_id == client_id,
            ClientContact.user_id == user_id,
        )
    )
    if contact is None:
        contact = ClientContact(
            agency_id=agency_id, client_id=client_id, user_id=user_id
        )
        db.add(contact)
        db.flush()
    return contact


def get_or_create_project(
    db: Session, agency_id, client_id, name: str, description: str
) -> Project:
    project = db.scalar(
        select(Project).where(
            Project.agency_id == agency_id,
            Project.name == name,
        )
    )
    if project is None:
        project = Project(
            agency_id=agency_id,
            client_id=client_id,
            name=name,
            description=description,
        )
        db.add(project)
        db.flush()
    return project


def get_or_create_project_member(db: Session, agency_id, project_id, user_id):
    member = db.scalar(
        select(ProjectMember).where(
            ProjectMember.agency_id == agency_id,
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
    )
    if member is None:
        member = ProjectMember(
            agency_id=agency_id, project_id=project_id, user_id=user_id
        )
        db.add(member)
        db.flush()
    return member


def get_or_create_task(
    db: Session,
    agency_id,
    project_id,
    title: str,
    *,
    description: str | None = None,
    status: str = "todo",
    priority: str = "medium",
    assignee_id=None,
    due_date: date | None = None,
    visibility: str = "internal",
) -> Task:
    task = db.scalar(
        select(Task).where(
            Task.agency_id == agency_id,
            Task.project_id == project_id,
            Task.title == title,
        )
    )
    if task is None:
        task = Task(
            agency_id=agency_id,
            project_id=project_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            assignee_id=assignee_id,
            due_date=due_date,
            visibility=visibility,
        )
        db.add(task)
        db.flush()
    return task


def get_or_create_comment(
    db: Session, agency_id, task_id, user_id, content: str, visibility: str
):
    comment = db.scalar(
        select(Comment).where(
            Comment.task_id == task_id,
            Comment.user_id == user_id,
            Comment.content == content,
        )
    )
    if comment is None:
        comment = Comment(
            agency_id=agency_id,
            task_id=task_id,
            user_id=user_id,
            content=content,
            visibility=visibility,
        )
        db.add(comment)
        db.flush()
    return comment


def get_or_create_time_entry(
    db: Session,
    agency_id,
    task_id,
    user_id,
    duration_minutes: int,
    note: str,
    entry_date: date,
):
    entry = db.scalar(
        select(TimeEntry).where(
            TimeEntry.task_id == task_id,
            TimeEntry.user_id == user_id,
            TimeEntry.note == note,
            TimeEntry.entry_date == entry_date,
        )
    )
    if entry is None:
        entry = TimeEntry(
            agency_id=agency_id,
            task_id=task_id,
            user_id=user_id,
            duration_minutes=duration_minutes,
            note=note,
            entry_date=entry_date,
        )
        db.add(entry)
        db.flush()
    return entry


def get_or_create_file(
    db: Session,
    agency_id,
    task_id,
    uploaded_by,
    file_name: str,
    content: bytes,
    visibility: str,
    approval_status: str = "pending",
    reviewed_by=None,
    review_note: str | None = None,
):
    file_record = db.scalar(
        select(File).where(
            File.agency_id == agency_id,
            File.task_id == task_id,
            File.file_name == file_name,
        )
    )
    if file_record is not None:
        return file_record

    storage_key = f"seed_{task_id}_{file_name}"
    save_file(storage_key, content)

    file_record = File(
        agency_id=agency_id,
        task_id=task_id,
        uploaded_by=uploaded_by,
        file_name=file_name,
        storage_key=storage_key,
        visibility=visibility,
        approval_status=approval_status,
    )
    db.add(file_record)
    db.flush()

    if reviewed_by is not None and approval_status != "pending":
        db.add(
            FileApprovalHistory(
                agency_id=agency_id,
                file_id=file_record.id,
                reviewed_by=reviewed_by,
                status=approval_status,
                note=review_note,
            )
        )
        db.flush()

    return file_record


def get_or_create_invitation(
    db: Session,
    agency_id,
    email: str,
    role: str,
    invited_by,
    client_id=None,
    status: str = "pending",
) -> tuple[Invitation, str]:
    email = email.lower()
    invitation = db.scalar(
        select(Invitation).where(
            Invitation.agency_id == agency_id,
            func.lower(Invitation.email) == email,
            Invitation.role == role,
            Invitation.status == status,
        )
    )
    if invitation is not None:
        return invitation, ""

    token = generate_invitation_token()
    accepted_at = (
        datetime.now(timezone.utc) if status == "accepted" else None
    )

    invitation = Invitation(
        agency_id=agency_id,
        email=email,
        role=role,
        client_id=client_id,
        token_hash=hash_invitation_token(token),
        status=status,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        invited_by=invited_by,
        accepted_at=accepted_at,
    )
    db.add(invitation)
    db.flush()
    return invitation, token


def main() -> None:
    with Session(engine) as db:
        # ---------------------------------------------------------------
        # Tenants (agencies)
        # ---------------------------------------------------------------
        northwind = get_or_create_agency(db, "Northwind Digital")
        brightside = get_or_create_agency(db, "Brightside Studio")

        # ---------------------------------------------------------------
        # People
        # ---------------------------------------------------------------
        ada = get_or_create_user(db, "Ada Lovelace", "ada@northwind.test")
        grace = get_or_create_user(db, "Grace Hopper", "grace@northwind.test")
        pat = get_or_create_user(db, "Pat Jordan", "pat@dual.test")
        linus = get_or_create_user(db, "Linus Pauling", "linus@brightside.test")
        mika = get_or_create_user(db, "Mika Sato", "mika@brightside.test")
        carol = get_or_create_user(db, "Carol Danvers", "carol@acme.test")
        dana = get_or_create_user(db, "Dana Scully", "dana@globex.test")
        sam = get_or_create_user(db, "Sam Rivera", "sam@dualclients.test")

        # Agency memberships
        get_or_create_membership(db, northwind.id, ada.id, "agency_admin")
        get_or_create_membership(db, northwind.id, grace.id, "agency_member")
        get_or_create_membership(db, northwind.id, pat.id, "agency_member")
        get_or_create_membership(db, brightside.id, linus.id, "agency_admin")
        get_or_create_membership(db, brightside.id, mika.id, "agency_member")

        # Clients
        acme = get_or_create_client(db, northwind.id, "Acme Corp")
        globex = get_or_create_client(db, brightside.id, "Globex")

        # Client contacts -- note Pat is an agency member at Northwind *and*
        # a client contact at Brightside: one identity, two tenants, two roles.
        get_or_create_client_contact(db, northwind.id, acme.id, carol.id)
        get_or_create_client_contact(db, northwind.id, acme.id, sam.id)
        get_or_create_client_contact(db, brightside.id, globex.id, dana.id)
        get_or_create_client_contact(db, brightside.id, globex.id, pat.id)
        get_or_create_client_contact(db, brightside.id, globex.id, sam.id)

        # ---------------------------------------------------------------
        # Projects
        # ---------------------------------------------------------------
        redesign = get_or_create_project(
            db,
            northwind.id,
            acme.id,
            "Website Redesign",
            "A full redesign of the Acme Corp marketing site.",
        )
        brand = get_or_create_project(
            db,
            northwind.id,
            acme.id,
            "Brand Identity System",
            "New logo, palette and brand guidelines for Acme Corp.",
        )
        mobile = get_or_create_project(
            db,
            brightside.id,
            globex.id,
            "Mobile App Build",
            "Cross-platform mobile app for Globex.",
        )

        # Project members (agency admins see every project without a row here)
        get_or_create_project_member(db, northwind.id, redesign.id, grace.id)
        get_or_create_project_member(db, northwind.id, redesign.id, pat.id)
        get_or_create_project_member(db, northwind.id, brand.id, grace.id)
        get_or_create_project_member(db, brightside.id, mobile.id, mika.id)

        # ---------------------------------------------------------------
        # Tasks -- a deliberate mix of internal and client-visible work
        # ---------------------------------------------------------------
        t_audit = get_or_create_task(
            db, northwind.id, redesign.id, "Discovery & content audit",
            description="Inventory existing pages and agree the new sitemap.",
            status="completed", priority="high", assignee_id=grace.id,
            due_date=days_from_now(-12), visibility="client_visible",
        )
        t_wire = get_or_create_task(
            db, northwind.id, redesign.id, "Wireframes for homepage",
            description="Low-fidelity wireframes for the landing experience.",
            status="in_progress", priority="high", assignee_id=grace.id,
            due_date=days_from_now(4), visibility="client_visible",
        )
        t_visual = get_or_create_task(
            db, northwind.id, redesign.id, "Homepage visual design",
            description="High-fidelity comps based on the approved wireframes.",
            status="todo", priority="medium", assignee_id=pat.id,
            due_date=days_from_now(9), visibility="client_visible",
        )
        t_seo = get_or_create_task(
            db, northwind.id, redesign.id, "Internal SEO keyword research",
            description="Agency-only research; not shared with the client.",
            status="in_progress", priority="medium", assignee_id=grace.id,
            visibility="internal",
        )
        t_staging = get_or_create_task(
            db, northwind.id, redesign.id, "Set up staging environment",
            description="Provision staging hosting and CI deploys.",
            status="todo", priority="low", assignee_id=pat.id,
            visibility="internal",
        )
        t_a11y = get_or_create_task(
            db, northwind.id, redesign.id, "Accessibility audit",
            description="WCAG AA pass across all templates.",
            status="completed", priority="medium", assignee_id=grace.id,
            visibility="internal",
        )
        t_logo = get_or_create_task(
            db, northwind.id, brand.id, "Logo concept exploration",
            description="Three directions for the new Acme wordmark.",
            status="in_progress", priority="high", assignee_id=grace.id,
            due_date=days_from_now(6), visibility="client_visible",
        )
        t_brand_doc = get_or_create_task(
            db, northwind.id, brand.id, "Brand guideline document",
            description="Typesetting, spacing and usage rules.",
            status="todo", priority="medium", assignee_id=grace.id,
            visibility="internal",
        )
        t_b_arch = get_or_create_task(
            db, brightside.id, mobile.id, "Architecture spike",
            description="Evaluate state management and offline storage.",
            status="todo", priority="high", assignee_id=mika.id,
            visibility="internal",
        )
        t_b_onboard = get_or_create_task(
            db, brightside.id, mobile.id, "Onboarding flow screens",
            description="First-run experience for new Globex users.",
            status="in_progress", priority="medium", assignee_id=mika.id,
            visibility="client_visible",
        )

        # ---------------------------------------------------------------
        # Comments -- including an internal note a client must never see
        # ---------------------------------------------------------------
        get_or_create_comment(
            db, northwind.id, t_wire.id, grace.id,
            "First pass of the wireframes is ready for your review.",
            "client_visible",
        )
        get_or_create_comment(
            db, northwind.id, t_wire.id, carol.id,
            "Love the direction. Could we make the hero section larger?",
            "client_visible",
        )
        get_or_create_comment(
            db, northwind.id, t_wire.id, grace.id,
            "Internal note: double-check contrast before the next round.",
            "internal",
        )
        get_or_create_comment(
            db, northwind.id, t_logo.id, carol.id,
            "Excited to see the concepts -- no rush, quality first.",
            "client_visible",
        )

        # ---------------------------------------------------------------
        # Time entries (agency staff only)
        # ---------------------------------------------------------------
        get_or_create_time_entry(db, northwind.id, t_audit.id, grace.id, 180, "Content inventory", days_from_now(-12))
        get_or_create_time_entry(db, northwind.id, t_wire.id, grace.id, 240, "Wireframing session", days_from_now(-1))
        get_or_create_time_entry(db, northwind.id, t_wire.id, grace.id, 150, "Wireframe revisions", TODAY)
        get_or_create_time_entry(db, northwind.id, t_visual.id, pat.id, 90, "Moodboard exploration", TODAY)
        get_or_create_time_entry(db, northwind.id, t_a11y.id, grace.id, 120, "Accessibility sweep", days_from_now(-5))
        get_or_create_time_entry(db, brightside.id, t_b_onboard.id, mika.id, 135, "Onboarding screens", days_from_now(-2))

        # ---------------------------------------------------------------
        # Files & a client approval
        # ---------------------------------------------------------------
        get_or_create_file(
            db, northwind.id, t_wire.id, grace.id,
            "homepage-wireframes.txt",
            b"Homepage wireframes (v1) - hero, features, pricing, footer.\n",
            visibility="client_visible", approval_status="approved",
            reviewed_by=carol.id, review_note="Approved - looks great!",
        )
        get_or_create_file(
            db, northwind.id, t_seo.id, grace.id,
            "seo-keyword-notes.txt",
            b"Internal keyword research notes. Agency eyes only.\n",
            visibility="internal", approval_status="pending",
        )
        get_or_create_file(
            db, northwind.id, t_wire.id, grace.id,
            "internal-wireframe-notes.txt",
            b"Internal critique notes for the next wireframe round.\n",
            visibility="internal", approval_status="pending",
        )
        get_or_create_file(
            db, northwind.id, t_visual.id, pat.id,
            "homepage-mockups.txt",
            b"Homepage visual mockups (v1) - hero, feature grid, CTA.\n",
            visibility="client_visible", approval_status="pending",
        )

        # ---------------------------------------------------------------
        # Invitations (demonstrates the invite-race guard)
        # ---------------------------------------------------------------
        invitation, invitation_token = get_or_create_invitation(
            db, northwind.id, "newbuilder@northwind.test",
            "agency_member", ada.id, status="pending",
        )
        get_or_create_invitation(
            db, northwind.id, "grace@northwind.test",
            "agency_member", ada.id, status="accepted",
        )

        db.commit()

        print("Seed complete.\n")
        print("=" * 64)
        print("All demo accounts use the password:", DEMO_PASSWORD)
        print("=" * 64)
        print(f"Northwind Digital (agency admin) : ada@northwind.test")
        print(f"Northwind Digital (agency member): grace@northwind.test")
        print(f"Northwind Digital (agency member): pat@dual.test")
        print(f"  ^ Pat is ALSO a client contact for Globex at Brightside.")
        print(f"Acme Corp         (client user)  : carol@acme.test")
        print(f"Brightside Studio (agency admin) : linus@brightside.test")
        print(f"Brightside Studio (agency member): mika@brightside.test")
        print(f"Globex            (client user)  : dana@globex.test")
        print(f"Both agencies     (client user)  : sam@dualclients.test")
        print("=" * 64)
        if invitation_token:
            print(f"Pending staff invitation token   : {invitation_token}")
        print("=" * 64)


if __name__ == "__main__":
    main()
