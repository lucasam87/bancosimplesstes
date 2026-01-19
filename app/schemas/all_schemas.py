from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

# Shared properties
class UserBase(BaseModel):
    name: str
    email: EmailStr
    cpf: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: str
    is_active: bool = True

# Account
class AccountBase(BaseModel):
    number: str
    balance: float
    credit_limit: float
    score: Optional[int] = 450

class AccountResponse(AccountBase):
    id: str
    user_id: str

# Transaction
class TransactionBase(BaseModel):
    amount: float = Field(..., gt=0)

class TransactionCreate(TransactionBase):
    type: str # 'deposit', 'withdraw', 'transfer_out', 'transfer_in'
    category: Optional[str] = "Outros"

class TransactionResponse(TransactionBase):
    id: str
    type: str
    category: str
    timestamp: str
    balance_after: float
    account_id: str

class TransferCreate(BaseModel):
    destination_account: str
    amount: float = Field(..., gt=0)
    category: Optional[str] = "Transferência"

class CreditAnalysisCreate(BaseModel):
    age: int
    mother_name: str
    monthly_income: float = Field(..., gt=0)
    assets_value: float = Field(..., ge=0)

class CreditAnalysisResponse(BaseModel):
    id: str
    status: str
    ai_feedback: str
    score: int
    approved_limit: float
    timestamp: str

class LoanCreate(BaseModel):
    amount: float = Field(..., gt=0)
    installments: int = Field(..., gt=0, le=24)

class LoanResponse(BaseModel):
    id: str
    amount: float
    installments: int
    interest_rate: float
    installment_amount: float
    total_to_pay: float
    status: str
    timestamp: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    sub: Optional[str] = None
