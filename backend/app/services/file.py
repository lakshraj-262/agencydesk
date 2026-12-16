from pathlib import Path
from uuid import UUID, uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.repositories.file import (
    create_approval_history,
    create_file,
    get_file_approval_history,
    get_file_by_id,
    get_files_by_task,
)
from app.services.comment import check_task_access
from app.services.file_storage import (
    delete_file,
    read_file,
    save_file,
)


MAX_FILE_SIZE = 10 * 1024 * 1024


def upload_task_file(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    user_id: UUID,
    file_name: str,
    content: bytes,
    visibility: str,
):
    task, role = check_task_access(
        db, agency_id, project_id, task_id, user_id
    )

    if role == "client_user":
        raise HTTPException(
            status_code=403,
            detail="Client users cannot upload files",
        )

    if visibility not in ("internal", "client_visible"):
        raise HTTPException(
            status_code=422,
            detail="Invalid file visibility",
        )

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit",
        )

    safe_name = Path(file_name).name.strip()

    if not safe_name:
        raise HTTPException(
            status_code=400,
            detail="Invalid file name",
        )

    storage_key = f"{uuid4().hex}{Path(safe_name).suffix[:20]}"

    save_file(storage_key, content)

    try:
        return create_file(
            db=db,
            agency_id=agency_id,
            task_id=task_id,
            uploaded_by=user_id,
            file_name=safe_name,
            storage_key=storage_key,
            visibility=visibility,
        )
    except Exception:
        db.rollback()
        delete_file(storage_key)
        raise


def list_task_files(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    user_id: UUID,
):
    task, role = check_task_access(
        db, agency_id, project_id, task_id, user_id
    )

    return get_files_by_task(
        db,
        agency_id,
        task_id,
        client_only=(role == "client_user"),
    )


def download_task_file(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    file_id: UUID,
    user_id: UUID,
):
    task, role = check_task_access(
        db, agency_id, project_id, task_id, user_id
    )

    file_record = get_file_by_id(
        db, agency_id, task_id, file_id
    )

    if file_record is None:
        raise HTTPException(status_code=404, detail="File not found")

    if role == "client_user" and file_record.visibility != "client_visible":
        raise HTTPException(status_code=404, detail="File not found")

    try:
        content = read_file(file_record.storage_key)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Stored file not found")

    return file_record, content


def review_task_file(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    file_id: UUID,
    user_id: UUID,
    approval_status: str,
    note: str | None,
):
    task, role = check_task_access(
        db, agency_id, project_id, task_id, user_id
    )

    if role != "client_user":
        raise HTTPException(
            status_code=403,
            detail="Only client users can review files",
        )

    file_record = get_file_by_id(
        db, agency_id, task_id, file_id
    )

    if file_record is None or file_record.visibility != "client_visible":
        raise HTTPException(status_code=404, detail="File not found")

    try:
        file_record.approval_status = approval_status

        create_approval_history(
            db=db,
            agency_id=agency_id,
            file_id=file_id,
            reviewed_by=user_id,
            approval_status=approval_status,
            note=note,
        )

        db.commit()
        db.refresh(file_record)

    except Exception:
        db.rollback()
        raise

    return file_record


def list_file_reviews(
    db: Session,
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    file_id: UUID,
    user_id: UUID,
):
    task, role = check_task_access(
        db, agency_id, project_id, task_id, user_id
    )

    file_record = get_file_by_id(
        db, agency_id, task_id, file_id
    )

    if file_record is None:
        raise HTTPException(status_code=404, detail="File not found")

    if role == "client_user" and file_record.visibility != "client_visible":
        raise HTTPException(status_code=404, detail="File not found")

    return get_file_approval_history(db, agency_id, file_id)