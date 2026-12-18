from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from app.schemas.auth import TokenResponse
from app.services.auth import authenticate_user
from app.database.session import get_db
from app.schemas.auth import UserRegister, UserResponse
from app.services.auth import register_user
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    user_data: UserRegister,
    db: Session = Depends(get_db),
):
    try:
        user = register_user(
            db=db,
            email=str(user_data.email),
            password=user_data.password,
        )

        return user

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )

@router.post("/login", response_model=TokenResponse)
def login(
    user_data: UserRegister,
    db: Session = Depends(get_db),
):
    try:
        access_token = authenticate_user(
            db=db,
            email=str(user_data.email),
            password=user_data.password,
        )

        return TokenResponse(access_token=access_token)

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user