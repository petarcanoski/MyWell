from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user_id
from app.core.security import create_access_token, verify_password
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.schemas.auth import ProfileUpdate
from app.services import user_store

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest) -> UserResponse:
    """Register a new user with email and password."""
    existing_user = user_store.get_user_by_email(payload.email)

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    user = user_store.create_user(payload.name, payload.email, payload.password, age=payload.age, gender=payload.gender)
    return UserResponse(id=user["id"], name=user["name"], email=user["email"], age=user.get("age"), gender=user.get("gender"))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest) -> TokenResponse:
    """Authenticate user and return JWT access token."""
    user = user_store.get_user_by_email(payload.email)

    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token = create_access_token(subject=user["id"])
    return TokenResponse(accessToken=token)


@router.get("/me", response_model=UserResponse)
def get_current_user(current_user_id: Annotated[str, Depends(get_current_user_id)]) -> UserResponse:
    """Get current authenticated user profile."""
    user = user_store.get_user_by_id(current_user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserResponse(id=user["id"], name=user["name"], email=user["email"], age=user.get("age"), gender=user.get("gender"))


@router.put("/me", response_model=UserResponse)
def update_current_user(payload: ProfileUpdate, current_user_id: Annotated[str, Depends(get_current_user_id)]) -> UserResponse:
    """Update the current authenticated user's profile (name, age, gender)."""
    updated = user_store.update_user(current_user_id, name=payload.name, age=payload.age, gender=payload.gender)
    if not updated:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(id=updated["id"], name=updated["name"], email=updated["email"], age=updated.get("age"), gender=updated.get("gender"))


