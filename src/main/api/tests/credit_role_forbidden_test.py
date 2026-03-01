import pytest
from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.models.credit_request import CreditRequest
from src.main.api.spec.request_specs import RequestSpecs
from src.main.api.spec.response_specs import ResponseSpecs

@pytest.mark.api
class TestCreditRoleForbidden:
    def test_credit_request_forbidden_for_role_user(self, api_manager, create_user_request):
        account = api_manager.user_steps.create_account(create_user_request)
        ValidateCrudRequester(
            RequestSpecs.auth_headers(create_user_request.username, create_user_request.password),
            Endpoint.CREDIT_REQUEST_FORBIDDEN,
            ResponseSpecs.request_forbidden()
        ).post(CreditRequest(accountId=account.id, amount=5000, termMonths=12))