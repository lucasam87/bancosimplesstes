from fastapi import APIRouter, Depends, HTTPException
from typing import Any
from app.api import deps
from app.services import transaction_service, ai_service
from app.schemas.all_schemas import CreditAnalysisCreate
from app.core.firebase_db import db
from datetime import datetime
from google.cloud import firestore

router = APIRouter()

@router.post("/apply")
def apply_for_credit(
    application_in: CreditAnalysisCreate,
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Analyze with AI
    analysis_result = ai_service.analyze_credit_with_ai(
        age=application_in.age,
        mother_name=application_in.mother_name,
        monthly_income=application_in.monthly_income,
        assets_value=application_in.assets_value
    )
    
    # Save analysis record to Firestore subcollection
    analysis_data = {
        "account_id": account["id"],
        "age": application_in.age,
        "mother_name": application_in.mother_name,
        "monthly_income": float(application_in.monthly_income),
        "assets_value": float(application_in.assets_value),
        "status": analysis_result["status"],
        "ai_feedback": analysis_result["ai_feedback"],
        "approved_limit": float(analysis_result.get("approved_limit", 0)),
        "score": analysis_result.get("score", 0),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    db.collection("credit_applications").add(analysis_data)
    
    # If approved, update account limit and score
    if analysis_result["status"] == "approved":
        account_ref = db.collection("accounts").document(account["id"])
        account_ref.update({
            "credit_limit": float(analysis_result["approved_limit"]),
            "score": analysis_result.get("score", 0)
        })
    
    return analysis_data

@router.get("/status")
def get_credit_status(
    current_user: dict = Depends(deps.get_current_user)
) -> Any:
    account = transaction_service.get_account_by_user_id(user_id=current_user["id"])
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    query = db.collection("credit_applications") \
              .where("account_id", "==", account["id"]) \
              .order_by("timestamp", direction=firestore.Query.DESCENDING) \
              .limit(1).stream()
    
    last_analysis = next(query, None)
    if not last_analysis:
        raise HTTPException(status_code=404, detail="No credit application found")
        
    return {**last_analysis.to_dict(), "id": last_analysis.id}
