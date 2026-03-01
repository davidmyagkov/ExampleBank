import pytest
from src.main.api.spec.request_specs import RequestSpecs
from src.main.api.spec.response_specs import ResponseSpecs
from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester

@pytest.mark.api
class TestDeposit:
    def test_deposit_increases_balance(self, api_manager, create_user_request):
        account = api_manager.user_steps.create_account(create_user_request)
        api_manager.user_steps.deposit(create_user_request, account.id, 1000)
        transaction = api_manager.user_steps.get_transactions(create_user_request, account.id)
        assert transaction.balance >= 1000
        assert any(t.type == "deposit" for t in transaction.transactions)