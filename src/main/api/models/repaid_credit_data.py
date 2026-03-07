from src.main.api.models.base_model import BaseModel
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.credit_request_response import CreditRequestResponse
from src.main.api.models.credit_repay_request import CreditRepayRequest


class RepaidCreditData(BaseModel):
    user: CreateUserRequest
    account: CreateAccountResponse
    credit: CreditRequestResponse
    repay_request: CreditRepayRequest