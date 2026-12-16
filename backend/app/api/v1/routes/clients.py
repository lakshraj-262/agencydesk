from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User
from app.schemas.client import ClientCreate, ClientResponse
from app.services.client import (
    create_agency_client,
    list_agency_clients,
)

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.post(
    "/{agency_id}",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_client_endpoint(
    agency_id: UUID,
    data: ClientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_agency_client(
            db=db,
            agency_id=agency_id,
            current_user_id=current_user.id,
            name=data.name,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))


@router.get(
    "/{agency_id}",
    response_model=list[ClientResponse],
)
def list_clients_endpoint(
    agency_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_agency_clients(
        db=db,
        agency_id=agency_id,
        current_user_id=current_user.id,
    )