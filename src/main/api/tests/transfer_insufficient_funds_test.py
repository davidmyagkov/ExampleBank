import pytest
from http import HTTPStatus

from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.spec.request_specs import RequestSpecs
from src.main.api.spec.response_specs import ResponseSpecs


@pytest.mark.api
class TestTransferInsufficientFunds:

    def test_transfer_more_than_balance_should_fail_and_not_change_balance(self, api_manager, create_user_request):
        user = create_user_request
        acc_from = api_manager.user_steps.create_account(user)
        acc_to = api_manager.user_steps.create_account(user)

        api_manager.user_steps.deposit(user, acc_from.id, 1000)
        before = api_manager.user_steps.get_transactions(user, acc_from.id).balance

        ValidateCrudRequester(
            RequestSpecs.auth_headers(user.username, user.password),
            Endpoint.ACCOUNT_TRANSFER,
            ResponseSpecs.request_status_in(HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY, HTTPStatus.CONFLICT)
        ).post(
            TransferRequest(fromAccountId=acc_from.id, toAccountId=acc_to.id, amount=9999)
        )

        after = api_manager.user_steps.get_transactions(user, acc_from.id).balance
        assert after == before