from io import BytesIO
from uuid import UUID
from urllib.parse import quote
from fastapi import (
    APIRouter,
    Depends,
    File as UploadFileType,
    Form,
    HTTPException,
    UploadFile,
)
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.file import (
    FileApprovalHistoryResponse,
    FileApprovalRequest,
    FileResponse,
)
from app.services.file import (
    download_task_file,
    list_file_reviews,
    list_task_files,
    review_task_file,
    upload_task_file,
)

router = APIRouter(prefix="/files", tags=["Files & Client Approval"])


@router.post(
    "/{agency_id}/{project_id}/{task_id}",
    response_model=FileResponse,
    status_code=201,
)
def upload_file_endpoint(
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    uploaded_file: UploadFile,
    visibility: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = uploaded_file.file.read(10 * 1024 * 1024 + 1)

    return upload_task_file(
        db=db,
        agency_id=agency_id,
        project_id=project_id,
        task_id=task_id,
        user_id=current_user.id,
        file_name=uploaded_file.filename or "",
        content=content,
        visibility=visibility,
    )


@router.get(
    "/{agency_id}/{project_id}/{task_id}",
    response_model=list[FileResponse],
)
def list_files_endpoint(
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_task_files(
        db, agency_id, project_id, task_id, current_user.id
    )


@router.get(
    "/{agency_id}/{project_id}/{task_id}/{file_id}/download",
)
def download_file_endpoint(
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    file_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    file_record, content = download_task_file(
        db,
        agency_id,
        project_id,
        task_id,
        file_id,
        current_user.id,
    )

    encoded_filename = quote(file_record.file_name, safe="")

    return StreamingResponse(
        BytesIO(content),
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": (
                f"attachment; filename*=UTF-8''{encoded_filename}"
            )
        },
    )


@router.post(
    "/{agency_id}/{project_id}/{task_id}/{file_id}/review",
    response_model=FileResponse,
)
def review_file_endpoint(
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    file_id: UUID,
    payload: FileApprovalRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return review_task_file(
        db,
        agency_id,
        project_id,
        task_id,
        file_id,
        current_user.id,
        payload.status,
        payload.note,
    )


@router.get(
    "/{agency_id}/{project_id}/{task_id}/{file_id}/reviews",
    response_model=list[FileApprovalHistoryResponse],
)
def file_reviews_endpoint(
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    file_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_file_reviews(
        db,
        agency_id,
        project_id,
        task_id,
        file_id,
        current_user.id,
    )