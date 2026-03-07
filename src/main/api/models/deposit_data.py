from src.main.api.models.base_model import BaseModel
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_account_response import CreateAccountResponse


class DepositData(BaseModel):
    user: CreateUserRequest
    account: CreateAccountResponse
    deposit_amount: int