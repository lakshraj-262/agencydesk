from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.file import File
from app.models.file_approval_history import FileApprovalHistory


def create_file(
    db: Session,
    agency_id,
    task_id,
    uploaded_by,
    file_name,
    storage_key,
    visibility,
):
    file_record = File(
        agency_id=agency_id,
        task_id=task_id,
        uploaded_by=uploaded_by,
        file_name=file_name,
        storage_key=storage_key,
        visibility=visibility,
        approval_status="pending",
    )

    db.add(file_record)
    db.commit()
    db.refresh(file_record)

    return file_record


def get_file_by_id(db: Session, agency_id, task_id, file_id):
    return db.scalar(
        select(File).where(
            File.id == file_id,
            File.agency_id == agency_id,
            File.task_id == task_id,
        )
    )


def get_files_by_task(db: Session, agency_id, task_id, client_only=False):
    query = select(File).where(
        File.agency_id == agency_id,
        File.task_id == task_id,
    )

    if client_only:
        query = query.where(File.visibility == "client_visible")

    query = query.order_by(File.created_at.desc())

    return list(db.scalars(query).all())


def create_approval_history(
    db: Session,
    agency_id,
    file_id,
    reviewed_by,
    approval_status,
    note,
):
    history = FileApprovalHistory(
        agency_id=agency_id,
        file_id=file_id,
        reviewed_by=reviewed_by,
        status=approval_status,
        note=note,
    )

    db.add(history)
    db.flush()

    return history


def get_file_approval_history(db: Session, agency_id, file_id):
    query = (
        select(FileApprovalHistory)
        .where(
            FileApprovalHistory.agency_id == agency_id,
            FileApprovalHistory.file_id == file_id,
        )
        .order_by(FileApprovalHistory.created_at.asc())
    )

    return list(db.scalars(query).all())