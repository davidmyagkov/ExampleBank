from src.main.api.models.base_model import BaseModel
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_account_response import CreateAccountResponse


class RoleUserTwoAccounts(BaseModel):
    user: CreateUserRequest
    account1: CreateAccountResponse
    account2: CreateAccountResponse