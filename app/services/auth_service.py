from app.core.firebase_db import db
from app.schemas.all_schemas import UserCreate
from app.core.security import get_password_hash, verify_password
import random

def get_user_by_email(email: str):
    query = db.collection("users").where("email", "==", email).limit(1).stream()
    user_doc = next(query, None)
    if user_doc:
        data = user_doc.to_dict()
        data["id"] = user_doc.id
        return data
    return None

def get_user_by_cpf(cpf: str):
    query = db.collection("users").where("cpf", "==", cpf).limit(1).stream()
    user_doc = next(query, None)
    if user_doc:
        data = user_doc.to_dict()
        data["id"] = user_doc.id
        return data
    return None

def create_user(user: UserCreate):
    hashed_password = get_password_hash(user.password)
    user_data = {
        "email": user.email,
        "name": user.name,
        "cpf": user.cpf,
        "hashed_password": hashed_password,
        "is_active": True,
        "is_superuser": False
    }
    
    update_time, user_ref = db.collection("users").add(user_data)
    user_data["id"] = user_ref.id

    # Automatic Account Creation
    create_user_account(user_ref.id)
    
    return user_data

def create_user_account(user_id: str):
    # Generate unique account number
    while True:
        num = str(random.randint(10000, 99999))
        q = db.collection("accounts").where("number", "==", num).limit(1).stream()
        if not next(q, None):
            break
    
    account_data = {
        "user_id": user_id,
        "number": num,
        "balance": 0.0,
        "credit_limit": 1000.0,
        "score": 450
    }
    db.collection("accounts").add(account_data)

def authenticate_user(email: str, password: str):
    user = get_user_by_email(email)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user
