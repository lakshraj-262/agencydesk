from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.dashboard import DashboardResponse
from app.services.dashboard import get_dashboard_data

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard & Reporting"],
)


@router.get(
    "/{agency_id}",
    response_model=DashboardResponse,
)
def dashboard_endpoint(
    agency_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_dashboard_data(
        db=db,
        agency_id=agency_id,
        user_id=current_user.id,
    )