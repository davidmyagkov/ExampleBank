from pydantic import BaseModel

class CreditRequestResponse(BaseModel):
    id: int
    amount: float
    termMonths: int
    balance: float
    creditId: int