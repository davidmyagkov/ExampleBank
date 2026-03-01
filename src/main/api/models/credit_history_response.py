from typing import List
from src.main.api.models.base_model import BaseModel


class Credit(BaseModel):
    creditId: int
    accountId: int
    amount: int
    termMonths: int
    balance: int
    createdAt: str


class CreditHistoryResponse(BaseModel):
    userId: int
    credits: List[Credit]