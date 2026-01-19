from fastapi import HTTPException
from decimal import Decimal
from app.core.firebase_db import db
from datetime import datetime
from google.cloud import firestore

@firestore.transactional
def _request_loan_transaction(transaction, account_ref, amount, installments):
    snapshot = account_ref.get(transaction=transaction)
    if not snapshot.exists:
        raise HTTPException(status_code=404, detail="Account not found.")
    
    data = snapshot.to_dict()
    credit_limit = float(data.get("credit_limit", 0))
    
    if float(amount) > credit_limit:
        raise HTTPException(
            status_code=400, 
            detail=f"O valor solicitado excede seu limite de crédito disponível (R$ {credit_limit:.2f})."
        )

    # Interest logic
    interest_rate = 2.5 + (0.1 * installments)
    total_to_pay = float(amount) * (1 + (interest_rate * installments / 100))
    installment_amount = total_to_pay / installments

    # Create loan
    loan_ref = db.collection("loans").document()
    loan_data = {
        "account_id": account_ref.id,
        "amount": float(amount),
        "installments": installments,
        "interest_rate": interest_rate,
        "installment_amount": installment_amount,
        "total_to_pay": total_to_pay,
        "status": "active",
        "timestamp": datetime.utcnow().isoformat()
    }
    transaction.set(loan_ref, loan_data)

    # Update balance
    new_balance = float(data.get("balance", 0)) + float(amount)
    transaction.update(account_ref, {"balance": new_balance})

    # Record transaction
    tx_ref = db.collection("transactions").document()
    tx_data = {
        "account_id": account_ref.id,
        "type": "deposit",
        "category": "Empréstimo",
        "amount": float(amount),
        "balance_after": new_balance,
        "timestamp": datetime.utcnow().isoformat()
    }
    transaction.set(tx_ref, tx_data)
    
    loan_data["id"] = loan_ref.id
    return loan_data

def request_loan(account_id: str, amount: Decimal, installments: int):
    account_ref = db.collection("accounts").document(account_id)
    transaction = db.transaction()
    return _request_loan_transaction(transaction, account_ref, amount, installments)

def get_loans(account_id: str):
    docs = db.collection("loans") \
             .where("account_id", "==", account_id) \
             .order_by("timestamp", direction=firestore.Query.DESCENDING) \
             .stream()
    
    return [ {**doc.to_dict(), "id": doc.id} for doc in docs]
