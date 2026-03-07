from http import HTTPStatus
from typing import Iterable, Optional

from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.spec.request_specs import RequestSpecs
from src.main.api.spec.response_specs import ResponseSpecs
from src.main.api.steps.base_steps import BaseSteps


class UserSteps(BaseSteps):
    @staticmethod
    def _auth(user: CreateUserRequest) -> dict:
        return RequestSpecs.auth_headers(user.username, user.password)

    @staticmethod
    def _status_spec(statuses: Iterable[HTTPStatus]):
        statuses = tuple(statuses)
        if not statuses:
            raise ValueError("expected_statuses must not be empty")
        return ResponseSpecs.request_status_in(*statuses)

    def create_account(self, user: CreateUserRequest):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREATE_ACCOUNT,
            ResponseSpecs.request_created(),
        ).post()

    def create_account_conflict(self, user: CreateUserRequest):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREATE_ACCOUNT_CONFLICT,
            ResponseSpecs.request_conflict(),
        ).post()

    def create_account_fail(self, user: CreateUserRequest, expected_statuses: Iterable[HTTPStatus]) -> None:
        ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREATE_ACCOUNT,
            self._status_spec(expected_statuses),
        ).post()

    def deposit(self, user: CreateUserRequest, account_id: int, amount: float):
        request = DepositRequest(accountId=account_id, amount=amount)
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_DEPOSIT,
            ResponseSpecs.request_ok(),
        ).post(request)

    def deposit_fail(
        self,
        user: CreateUserRequest,
        account_id: int,
        amount: float,
        expected_statuses: Iterable[HTTPStatus],
    ) -> None:
        request = DepositRequest(accountId=account_id, amount=amount)
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_DEPOSIT,
            self._status_spec(expected_statuses),
        ).post(request)

    def transfer(self, user: CreateUserRequest, from_account_id: int, to_account_id: int, amount: float):
        request = TransferRequest(
            fromAccountId=from_account_id,
            toAccountId=to_account_id,
            amount=amount,
        )
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_TRANSFER,
            ResponseSpecs.request_ok(),
        ).post(request)

    def transfer_fail(
        self,
        user: CreateUserRequest,
        from_account_id: int,
        to_account_id: int,
        amount: float,
        expected_statuses: Iterable[HTTPStatus],
    ) -> None:
        request = TransferRequest(
            fromAccountId=from_account_id,
            toAccountId=to_account_id,
            amount=amount,
        )
        ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_TRANSFER,
            self._status_spec(expected_statuses),
        ).post(request)

    def get_transactions(self, user: CreateUserRequest, account_id: int):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_TRANSACTIONS,
            ResponseSpecs.request_ok(),
        ).get(f"/{account_id}")

    def credit_request(self, user: CreateUserRequest, request: CreditRequest):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REQUEST,
            ResponseSpecs.request_created(),
        ).post(request)

    def credit_request_forbidden(self, user: CreateUserRequest, request: CreditRequest) -> None:
        ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REQUEST,
            ResponseSpecs.request_forbidden(),
        ).post(request)

    def credit_request_second_active_fail(self, user: CreateUserRequest, request: CreditRequest) -> None:
        ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REQUEST,
            self._status_spec([
                HTTPStatus.FORBIDDEN,
                HTTPStatus.CONFLICT,
                HTTPStatus.BAD_REQUEST,
                HTTPStatus.UNPROCESSABLE_ENTITY,
                HTTPStatus.NOT_FOUND,
            ]),
        ).post(request)

    def credit_history(self, user: CreateUserRequest):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_HISTORY,
            ResponseSpecs.request_ok(),
        ).get()

    def credit_repay(self, user: CreateUserRequest, request: CreditRepayRequest):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REPAY,
            ResponseSpecs.request_ok(),
        ).post(request)

    def credit_repay_conflict(self, user: CreateUserRequest, request: CreditRepayRequest):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REPAY,
            ResponseSpecs.request_conflict(),
        ).post(request)

    def credit_repay_unprocessable(self, user: CreateUserRequest, request: CreditRepayRequest):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REPAY,
            ResponseSpecs.request_unprocessable_entity(),
        ).post(request)

    def _post_raw(self, user, endpoint, model):
        requester = CrudRequester(
            request_spec=self._auth(user),
            endpoint=endpoint,
            response_spec=lambda response: response,
        )
        return requester.post(model)

    def assert_transaction_in_history(
        self,
        transactions_response,
        transaction_type: str,
        amount: float,
        from_account_id: Optional[int] = None,
        to_account_id: Optional[int] = None,
    ) -> None:
        def matches(transaction) -> bool:
            if transaction.type != transaction_type:
                return False
            if float(transaction.amount) != float(amount):
                return False
            if from_account_id is not None and getattr(transaction, "fromAccountId", None) != from_account_id:
                return False
            if to_account_id is not None and getattr(transaction, "toAccountId", None) != to_account_id:
                return False
            return True

        assert any(matches(transaction) for transaction in transactions_response.transactions), [
            (
                transaction.type,
                transaction.amount,
                getattr(transaction, "fromAccountId", None),
                getattr(transaction, "toAccountId", None),
            )
            for transaction in transactions_response.transactions
        ]