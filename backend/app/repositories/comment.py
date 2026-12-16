from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.comment import Comment
from app.models.user import User


def create_comment(
    db: Session,
    agency_id,
    task_id,
    user_id,
    content: str,
    visibility: str,
):
    comment = Comment(
        agency_id=agency_id,
        task_id=task_id,
        user_id=user_id,
        content=content,
        visibility=visibility,
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return comment


def get_comments_by_task(
    db: Session,
    agency_id,
    task_id,
    client_only: bool = False,
):
    """Return comments with their author's display name.

    Each item is a plain dict matching ``CommentResponse`` so the API layer can
    expose who wrote each comment (and clients only ever see client-visible
    rows when ``client_only`` is set).
    """
    query = (
        select(Comment, User.name)
        .join(User, User.id == Comment.user_id)
        .where(
            Comment.agency_id == agency_id,
            Comment.task_id == task_id,
        )
    )

    if client_only:
        query = query.where(
            Comment.visibility == "client_visible"
        )

    query = query.order_by(Comment.created_at.asc())

    return [
        {
            "id": comment.id,
            "agency_id": comment.agency_id,
            "task_id": comment.task_id,
            "user_id": comment.user_id,
            "content": comment.content,
            "visibility": comment.visibility,
            "created_at": comment.created_at,
            "author_name": author_name,
        }
        for comment, author_name in db.execute(query).all()
    ]