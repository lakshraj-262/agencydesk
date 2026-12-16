from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentResponse
from app.services.comment import (
    create_task_comment,
    list_task_comments,
)

router = APIRouter(
    prefix="/comments",
    tags=["Comments"],
)


@router.post(
    "/{agency_id}/{project_id}/{task_id}",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_comment_endpoint(
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    payload: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_task_comment(
        db=db,
        agency_id=agency_id,
        project_id=project_id,
        task_id=task_id,
        user_id=current_user.id,
        content=payload.content,
        visibility=payload.visibility,
    )


@router.get(
    "/{agency_id}/{project_id}/{task_id}",
    response_model=list[CommentResponse],
)
def list_comments_endpoint(
    agency_id: UUID,
    project_id: UUID,
    task_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_task_comments(
        db=db,
        agency_id=agency_id,
        project_id=project_id,
        task_id=task_id,
        user_id=current_user.id,
    )