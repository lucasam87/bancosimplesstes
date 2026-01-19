from fastapi import APIRouter, Depends, HTTPException
from typing import Any
import random
from app.api import deps
from app.services import transaction_service
from app.core.firebase_db import db
from datetime import datetime

router = APIRouter()

@router.get("/me")
def get_my_card(
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
        
    query = db.collection("cards").where("account_id", "==", account["id"]).limit(1).stream()
    card_doc = next(query, None)
    
    if not card_doc:
        raise HTTPException(status_code=404, detail="Card not found")
        
    return {**card_doc.to_dict(), "id": card_doc.id}

@router.post("/request")
def request_card(
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
        
    # Check if already has a card
    query = db.collection("cards").where("account_id", "==", account["id"]).limit(1).stream()
    if next(query, None):
        raise HTTPException(status_code=400, detail="User already has a card")

    card_number = f"4{random.randint(100,999)} {random.randint(1000,9999)} {random.randint(1000,9999)} {random.randint(1000,9999)}"
    new_card = {
        "account_id": account["id"],
        "card_number": card_number,
        "expiry_date": "12/29",
        "cvv": str(random.randint(100, 999)),
        "limit": float(account.get("credit_limit", 1000)),
        "status": "active",
        "timestamp": datetime.utcnow().isoformat()
    }
    
    update_time, card_ref = db.collection("cards").add(new_card)
    new_card["id"] = card_ref.id
    return new_card

@router.post("/block")
def toggle_block_card(
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
        
    query = db.collection("cards").where("account_id", "==", account["id"]).limit(1).stream()
    card_doc = next(query, None)
    
    if not card_doc:
         raise HTTPException(status_code=404, detail="Card not found")
         
    card_data = card_doc.to_dict()
    new_status = "blocked" if card_data["status"] == "active" else "active"
    
    card_doc.reference.update({"status": new_status})
    card_data["status"] = new_status
    card_data["id"] = card_doc.id
    return card_data

@router.get("/cvv")
def get_card_cvv(
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
        
    query = db.collection("cards").where("account_id", "==", account["id"]).limit(1).stream()
    card_doc = next(query, None)
    
    if not card_doc:
         raise HTTPException(status_code=404, detail="Card not found")
         
    return {"cvv": card_doc.to_dict().get("cvv")}
