from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta
from typing import Any
from app.core import security, config
from app.api import deps
from app.schemas.all_schemas import UserCreate, UserResponse, Token
from app.services import auth_service

router = APIRouter()

@router.post("/register", response_model=UserResponse)
def register(user_in: UserCreate) -> Any:
    # Check if user exists
    if auth_service.get_user_by_email(user_in.email):
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )
    if auth_service.get_user_by_cpf(user_in.cpf):
        raise HTTPException(
            status_code=400,
            detail="The user with this CPF already exists in the system.",
        )
    
    return auth_service.create_user(user_in)

@router.post("/login", response_model=Token)
def login_access_token(form_data: OAuth2PasswordRequestForm = Depends()) -> Any:
    user = auth_service.authenticate_user(form_data.username, form_data.password)
    
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    access_token_expires = timedelta(minutes=config.settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    access_token = security.create_access_token(
        subject=user["id"], expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}
