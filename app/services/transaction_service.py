from fastapi import HTTPException
from decimal import Decimal
from app.core.firebase_db import db
from google.cloud import firestore
from datetime import datetime

def get_account_by_user_id(user_id: str):
    # In Firestore, we might store account info directly in the user document 
    # or in a separate collection. The current backend seems to assume a separate 'accounts' collection.
    # Let's assume accounts are linked via user_id.
    query = db.collection("accounts").where("user_id", "==", user_id).limit(1).stream()
    account_doc = next(query, None)
    if not account_doc:
        return None
    data = account_doc.to_dict()
    data["id"] = account_doc.id
    return data

def get_account(account_id: str):
    doc = db.collection("accounts").document(account_id).get()
    if not doc.exists:
        return None
    data = doc.to_dict()
    data["id"] = doc.id
    return data

@firestore.transactional
def _deposit_transaction(transaction, account_ref, amount, category):
    snapshot = account_ref.get(transaction=transaction)
    if not snapshot.exists:
        raise HTTPException(status_code=404, detail="Account not found.")
    
    current_balance = float(snapshot.get("balance"))
    new_balance = current_balance + float(amount)
    
    transaction.update(account_ref, {"balance": new_balance})
    
    # Create transaction record
    tx_ref = db.collection("transactions").document()
    tx_data = {
        "account_id": account_ref.id,
        "type": "deposit",
        "amount": float(amount),
        "category": category,
        "balance_after": new_balance,
        "timestamp": datetime.utcnow().isoformat()
    }
    transaction.set(tx_ref, tx_data)
    return tx_data

def deposit(account_id: str, amount: Decimal, category: str = "Outros"):
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Deposit amount must be positive.")
    
    account_ref = db.collection("accounts").document(account_id)
    transaction = db.transaction()
    return _deposit_transaction(transaction, account_ref, amount, category)

@firestore.transactional
def _withdraw_transaction(transaction, account_ref, amount, category):
    snapshot = account_ref.get(transaction=transaction)
    if not snapshot.exists:
        raise HTTPException(status_code=404, detail="Account not found.")
    
    current_balance = float(snapshot.get("balance"))
    if current_balance < float(amount):
        raise HTTPException(status_code=400, detail="Insufficient funds.")
        
    new_balance = current_balance - float(amount)
    transaction.update(account_ref, {"balance": new_balance})
    
    tx_ref = db.collection("transactions").document()
    tx_data = {
        "account_id": account_ref.id,
        "type": "withdraw",
        "amount": float(amount),
        "category": category,
        "balance_after": new_balance,
        "timestamp": datetime.utcnow().isoformat()
    }
    transaction.set(tx_ref, tx_data)
    return tx_data

def withdraw(account_id: str, amount: Decimal, category: str = "Outros"):
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Withdrawal amount must be positive.")
    
    account_ref = db.collection("accounts").document(account_id)
    transaction = db.transaction()
    return _withdraw_transaction(transaction, account_ref, amount, category)

def get_statement(account_id: str):
    docs = db.collection("transactions") \
             .where("account_id", "==", account_id) \
             .order_by("timestamp", direction=firestore.Query.DESCENDING) \
             .stream()
    
    return [doc.to_dict() for doc in docs]

@firestore.transactional
def _transfer_transaction(transaction, source_ref, dest_ref, amount, category):
    source_snap = source_ref.get(transaction=transaction)
    dest_snap = dest_ref.get(transaction=transaction)
    
    if not source_snap.exists or not dest_snap.exists:
        raise HTTPException(status_code=404, detail="One or more accounts not found.")
        
    source_balance = float(source_snap.get("balance"))
    if source_balance < float(amount):
        raise HTTPException(status_code=400, detail="Insufficient funds for transfer.")
        
    new_source_balance = source_balance - float(amount)
    new_dest_balance = float(dest_snap.get("balance")) + float(amount)
    
    transaction.update(source_ref, {"balance": new_source_balance})
    transaction.update(dest_ref, {"balance": new_dest_balance})
    
    # Record transactions
    tx_out_ref = db.collection("transactions").document()
    tx_in_ref = db.collection("transactions").document()
    
    now = datetime.utcnow().isoformat()
    
    tx_out_data = {
        "account_id": source_ref.id,
        "type": "transfer_out",
        "amount": float(amount),
        "category": category,
        "balance_after": new_source_balance,
        "timestamp": now,
        "destination": dest_ref.id
    }
    
    tx_in_data = {
        "account_id": dest_ref.id,
        "type": "transfer_in",
        "amount": float(amount),
        "category": category,
        "balance_after": new_dest_balance,
        "timestamp": now,
        "source": source_ref.id
    }
    
    transaction.set(tx_out_ref, tx_out_data)
    transaction.set(tx_in_ref, tx_in_data)
    
    return tx_out_data

def transfer(from_account_id: str, to_account_number: str, amount: Decimal, category: str = "Transferência"):
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Transfer amount must be positive.")
    
    # Find destination account by number
    dest_query = db.collection("accounts").where("number", "==", to_account_number).limit(1).stream()
    dest_doc = next(dest_query, None)
    if not dest_doc:
         raise HTTPException(status_code=404, detail="Destination account not found.")
    
    source_ref = db.collection("accounts").document(from_account_id)
    dest_ref = dest_doc.reference
    
    if source_ref.id == dest_ref.id:
        raise HTTPException(status_code=400, detail="Cannot transfer to the same account.")
        
    transaction = db.transaction()
    return _transfer_transaction(transaction, source_ref, dest_ref, amount, category)


