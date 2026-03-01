from enum import Enum
from typing import Optional, Type
from src.main.api.models.base_model import BaseModel
from dataclasses import dataclass

from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_response import CreateUserResponse
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.login_user_response import LoginUserResponse
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.models.account_transactions_response import AccountTransactionsResponse
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_history_response import CreditHistoryResponse
from src.main.api.models.credit_request_response import CreditRequestResponse


@dataclass
class EndpointConfiguration:
    url: str
    request_model: Optional[Type[BaseModel]]
    response_model: Optional[Type[BaseModel]]

class Endpoint(Enum):
    ADMIN_CREATE_USER = EndpointConfiguration(
        request_model = CreateUserRequest,
        url = "/admin/create",
        response_model = CreateUserResponse
    )

    ADMIN_DELETE_USER = EndpointConfiguration(
        request_model = None,
        url="/admin/users",
        response_model = None
    )

    LOGIN_USER = EndpointConfiguration(
        request_model = LoginUserRequest,
        url="/auth/token/login",
        response_model = LoginUserResponse
    )

    CREATE_ACCOUNT = EndpointConfiguration(
        request_model = None,
        url = "/account/create",
        response_model = CreateAccountResponse
    )

    CREATE_ACCOUNT_CONFLICT = EndpointConfiguration(
        request_model=None,
        url="/account/create",
        response_model=None
    )

    ACCOUNT_TRANSACTIONS_FORBIDDEN = EndpointConfiguration(
        request_model=None,
        url="/account/transactions",
        response_model=None
    )

    ACCOUNT_DEPOSIT = EndpointConfiguration(
        request_model=DepositRequest,
        url="/account/deposit",
        response_model=None
    )

    ACCOUNT_TRANSFER = EndpointConfiguration(
        request_model=TransferRequest,
        url="/account/transfer",
        response_model=None
    )

    ACCOUNT_TRANSACTIONS = EndpointConfiguration(
        request_model=None,
        url="/account/transactions",
        response_model=AccountTransactionsResponse
    )

    CREDIT_REQUEST = EndpointConfiguration(
        request_model=CreditRequest,
        url="/credit/request",
        response_model=CreditRequestResponse
    )

    CREDIT_REQUEST_CONFLICT = EndpointConfiguration(
        request_model=CreditRequest,
        url="/credit/request",
        response_model=None
    )

    CREDIT_REPAY = EndpointConfiguration(
        request_model=CreditRepayRequest,
        url="/credit/repay",
        response_model=None
    )

    CREDIT_HISTORY = EndpointConfiguration(
        request_model=None,
        url="/credit/history",
        response_model=CreditHistoryResponse
    )

    CREDIT_REQUEST_FORBIDDEN = EndpointConfiguration(
        request_model=CreditRequest,
        url="/credit/request",
        response_model=None
    )

    CREDIT_REQUEST_UNPROCESSABLE = EndpointConfiguration(
        request_model=CreditRequest,
        url="/credit/request",
        response_model=None
    )

    CREDIT_REQUEST_BAD = EndpointConfiguration(
        request_model=CreditRequest,
        url="/credit/request",
        response_model=None
    )

    CREDIT_REQUEST_FAIL = EndpointConfiguration(
        request_model=CreditRequest,
        url="/credit/request",
        response_model=None
    )

    ACCOUNT_DEPOSIT_BAD = EndpointConfiguration(
        request_model=DepositRequest,
        url="/account/deposit",
        response_model=None
    )

    ACCOUNT_TRANSFER_BAD = EndpointConfiguration(
        request_model=TransferRequest,
        url="/account/transfer",
        response_model=None
    )