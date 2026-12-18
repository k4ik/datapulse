from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.models.user import User
from app.database.session import get_db
from app.schemas.source import SourceCreate, SourceUpdate, SourceResponse
from app.services import source_service

router = APIRouter(
    prefix="/sources",
    tags=["Sources"],
)


@router.post(
    "/",
    response_model=SourceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_source(
    source_data: SourceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return source_service.create_source(
        db=db,
        source_data=source_data,
        user_id=current_user.id,
    )

@router.get("/", response_model=list[SourceResponse])
def get_sources(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return source_service.get_sources(
        db=db,
        user_id=current_user.id,
    )

@router.get("/{source_id}", response_model=SourceResponse)
def get_source(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    source = source_service.get_source(
        db=db,
        source_id=source_id,
        user_id=current_user.id,
    )

    if source is None:
        raise HTTPException(
            status_code=404,
            detail="Source not found",
        )

    return source

@router.patch("/{source_id}", response_model=SourceResponse)
def update_source(
    source_id: int,
    source_data: SourceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    source = source_service.update_source(
        db=db,
        source_id=source_id,
        source_data=source_data,
        user_id=current_user.id,
    )

    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found",
        )

    return source


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_source(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = source_service.delete_source(
        db=db,
        source_id=source_id,
        user_id=current_user.id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found",
        )

    return None