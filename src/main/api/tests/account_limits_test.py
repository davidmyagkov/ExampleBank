import pytest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.spec.request_specs import RequestSpecs
from src.main.api.spec.response_specs import ResponseSpecs
from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester


@pytest.mark.api
class TestAccountLimits:
    def test_create_only_two_accounts(self, api_manager, create_user_request):
        account1 = api_manager.user_steps.create_account(create_user_request)
        account2 = api_manager.user_steps.create_account(create_user_request)

        ValidateCrudRequester(
            RequestSpecs.auth_headers(create_user_request.username, create_user_request.password),
            Endpoint.CREATE_ACCOUNT_CONFLICT,
            ResponseSpecs.request_conflict()
        ).post()