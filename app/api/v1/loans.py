from fastapi import APIRouter, Depends, HTTPException
from typing import Any, List
from app.api import deps
from app.services import transaction_service, loan_service
from app.schemas.all_schemas import LoanCreate, LoanResponse

router = APIRouter()

@router.post("/request")
def request_loan(
    loan_in: LoanCreate,
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
        
    return loan_service.request_loan(
        account_id=account["id"], 
        amount=loan_in.amount, 
        installments=loan_in.installments
    )

@router.get("/list")
def list_loans(
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
        
    return loan_service.get_loans(account_id=account["id"])
