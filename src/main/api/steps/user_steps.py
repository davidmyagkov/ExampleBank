from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.spec.request_specs import RequestSpecs
from src.main.api.spec.response_specs import ResponseSpecs
from src.main.api.steps.base_steps import BaseSteps
from http import HTTPStatus
from typing import Iterable, Optional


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
            ResponseSpecs.request_created()
        ).post()


    def create_account_fail(self, user: CreateUserRequest, expected_statuses: Iterable[HTTPStatus]) -> None:
        ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREATE_ACCOUNT,
            self._status_spec(expected_statuses)
        ).post()

    def deposit(self, user: CreateUserRequest, account_id: int, amount: float):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_DEPOSIT,
            ResponseSpecs.request_ok()
        ).post(DepositRequest(accountId=account_id, amount=amount))

    def transfer(self, user: CreateUserRequest, from_account_id: int, to_account_id: int, amount: float):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_TRANSFER,
            ResponseSpecs.request_ok()
        ).post(TransferRequest(fromAccountId=from_account_id, toAccountId=to_account_id, amount=amount))

    def get_transactions(self, user: CreateUserRequest, account_id: int):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_TRANSACTIONS,
            ResponseSpecs.request_ok()
        ).get(f"/{account_id}")

    def credit_request(self, user: CreateUserRequest, account_id: int, amount: float, term_months: int):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REQUEST,
            ResponseSpecs.request_created()
        ).post(CreditRequest(accountId=account_id, amount=amount, termMonths=term_months))

    def credit_repay_expect(self, user: CreateUserRequest, credit_id: int, account_id: int, amount: float, response_spec):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REPAY,
            response_spec
        ).post(CreditRepayRequest(creditId=credit_id, accountId=account_id, amount=amount))

    def credit_repay(self, user: CreateUserRequest, credit_id: int, account_id: int, amount: float):
        return self.credit_repay_expect(user, credit_id, account_id, amount, ResponseSpecs.request_ok())

    def credit_repay_conflict(self, user: CreateUserRequest, credit_id: int, account_id: int, amount: float):
        return self.credit_repay_expect(user, credit_id, account_id, amount, ResponseSpecs.request_conflict())

    def credit_repay_unprocessable(self, user: CreateUserRequest, credit_id: int, account_id: int, amount: float):
        return self.credit_repay_expect(user, credit_id, account_id, amount,
                                        ResponseSpecs.request_unprocessable_entity())

    def credit_repay_bad(self, user: CreateUserRequest, credit_id: int, account_id: int, amount: float):
        return self.credit_repay_unprocessable(user, credit_id, account_id, amount)

    def credit_history(self, user: CreateUserRequest):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_HISTORY,
            ResponseSpecs.request_ok()
        ).get()

    def deposit_fail(
            self,
            user: CreateUserRequest,
            account_id: int,
            amount: float,
            expected_statuses: Iterable[HTTPStatus],
    ) -> None:
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_DEPOSIT,
            self._status_spec(expected_statuses)
        ).post(DepositRequest(accountId=account_id, amount=amount))

    def _post_raw(self, user, endpoint, model):
        requester = CrudRequester(
            request_spec=RequestSpecs.auth_headers(user.username, user.password),
            endpoint=endpoint,
            response_spec=lambda r: r  # no-op, проверим сами
        )
        return requester.post(model)

    def transfer_fail(
        self,
        user: CreateUserRequest,
        from_account_id: int,
        to_account_id: int,
        amount: float,
        expected_statuses: Iterable[HTTPStatus],
    ) -> None:
        ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_TRANSFER,
            self._status_spec(expected_statuses),
        ).post(
            TransferRequest(
                fromAccountId=from_account_id,
                toAccountId=to_account_id,
                amount=amount,
            )
        )


    def transfer_acl_fail(
            self,
            user: CreateUserRequest,
            from_account_id: int,
            to_account_id: int,
            amount: float,
    ) -> None:
        return self.transfer_fail(
            user=user,
            from_account_id=from_account_id,
            to_account_id=to_account_id,
            amount=amount,
            expected_statuses=[HTTPStatus.FORBIDDEN, HTTPStatus.NOT_FOUND],
        )

    def credit_request_fail(self, user, account_id: int, amount: float, term_months: int, expected_statuses: Iterable[HTTPStatus]):
        response = self._post_raw(
            user,
            Endpoint.CREDIT_REQUEST,
            CreditRequest(accountId=account_id, amount=amount, termMonths=term_months)
        )
        assert response.status_code in [s.value for s in expected_statuses], response.text
        return response

    def credit_repay_fail(
            self,
            user: CreateUserRequest,
            credit_id: int,
            account_id: int,
            amount: float,
            expected_statuses: Iterable[HTTPStatus],
    ) -> None:
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REPAY,
            self._status_spec(expected_statuses)
        ).post(CreditRepayRequest(creditId=credit_id, accountId=account_id, amount=amount))

    def credit_request_second_active_fail(self, user, account_id: int, amount: float, term_months: int):
        return self.credit_request_fail(
            user, account_id, amount, term_months,
            expected_statuses=[
                HTTPStatus.NOT_FOUND,
                HTTPStatus.CONFLICT,
                HTTPStatus.BAD_REQUEST,
                HTTPStatus.UNPROCESSABLE_ENTITY
            ]
        )


    def transfer_forbidden(
            self,
            user: CreateUserRequest,
            from_account_id: int,
            to_account_id: int,
            amount: float,
    ) -> None:
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.ACCOUNT_TRANSFER,
            ResponseSpecs.request_status_in(HTTPStatus.FORBIDDEN, HTTPStatus.NOT_FOUND),
        ).post(
            TransferRequest(
                fromAccountId=from_account_id,
                toAccountId=to_account_id,
                amount=amount,
            )
        )

    def create_account_conflict(self, user):
        return ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREATE_ACCOUNT_CONFLICT,
            ResponseSpecs.request_conflict(),
        ).post()


    def credit_request_forbidden(
        self,
        user: CreateUserRequest,
        account_id: int,
        amount: float,
        term_months: int,
    ) -> None:
        ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REQUEST,
            ResponseSpecs.request_forbidden(),
        ).post(CreditRequest(accountId=account_id, amount=amount, termMonths=term_months))


    def credit_request_second_active_fail(
        self,
        user: CreateUserRequest,
        account_id: int,
        amount: float,
        term_months: int,
    ) -> None:
        ValidateCrudRequester(
            self._auth(user),
            Endpoint.CREDIT_REQUEST,
            self._status_spec([
                HTTPStatus.CONFLICT,
                HTTPStatus.BAD_REQUEST,
                HTTPStatus.UNPROCESSABLE_ENTITY,
                HTTPStatus.NOT_FOUND,
            ]),
        ).post(CreditRequest(accountId=account_id, amount=amount, termMonths=term_months))

    def assert_transaction_in_history(
        self,
        transactions_response,
        transaction_type: str,
        amount: float,
        from_account_id: Optional[int] = None,
        to_account_id: Optional[int] = None,
    ) -> None:

        def _match(t) -> bool:
            if t.type != transaction_type:
                return False
            if float(t.amount) != float(amount):
                return False

            if from_account_id is not None and getattr(t, "fromAccountId", None) != from_account_id:
                return False
            if to_account_id is not None and getattr(t, "toAccountId", None) != to_account_id:
                return False

            return True

        assert any(_match(t) for t in transactions_response.transactions), [
            (t.type, t.amount, getattr(t, "fromAccountId", None), getattr(t, "toAccountId", None))
            for t in transactions_response.transactions
        ]

    def assert_transaction(
        self,
        user,
        account_id: int,
        transaction_type: str,
        amount: float,
        from_account_id: Optional[int] = None,
        to_account_id: Optional[int] = None,
    ) -> None:

        history = self.get_transactions(user, account_id)
        self.assert_transaction_in_history(
            transactions_response=history,
            transaction_type=transaction_type,
            amount=amount,
            from_account_id=from_account_id,
            to_account_id=to_account_id,
        )