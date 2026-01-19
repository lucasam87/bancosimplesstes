from fastapi import APIRouter, Depends, HTTPException
from typing import Any, List
from app.api import deps
from app.services import transaction_service
from app.schemas.all_schemas import TransactionCreate, TransferCreate

router = APIRouter()

@router.post("/deposit")
def deposit(
    transaction_in: TransactionCreate,
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    """
    Deposit money into the current user's account.
    """
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    return transaction_service.deposit(
        account_id=account["id"], 
        amount=transaction_in.amount,
        category=transaction_in.category
    )

@router.post("/withdraw")
def withdraw(
    transaction_in: TransactionCreate,
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    """
    Withdraw money from the current user's account.
    """
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    return transaction_service.withdraw(
        account_id=account["id"], 
        amount=transaction_in.amount,
        category=transaction_in.category
    )

@router.post("/transfer")
def transfer(
    transfer_in: TransferCreate,
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    """
    Transfer money to another account.
    """
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
        
    return transaction_service.transfer(
        from_account_id=account["id"], 
        to_account_number=transfer_in.destination_account, 
        amount=transfer_in.amount,
        category=transfer_in.category
    )

@router.get("/statement")
def get_statement(
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    """
    Get transaction history (statement).
    """
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
        
    return transaction_service.get_statement(account_id=account["id"])
