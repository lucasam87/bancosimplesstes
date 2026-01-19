from fastapi import APIRouter, Depends, HTTPException
from typing import Any
from app.api import deps
from app.services import transaction_service
from app.core.firebase_db import db

router = APIRouter()

@router.get("/me")
def get_my_account(
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    """
    Get current user's account information.
    """
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
        
    # Fetch latest score from account data directly (assuming it's stored there after analysis)
    # The transaction_service returns the whole dict
    return account
