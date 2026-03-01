import pytest
from src.main.api.models.create_user_request import CreateUserRequest


@pytest.mark.api
class TestCreditRepay:

    def test_credit_repay_full_once(self, api_manager, credit_secret_user):
        user = credit_secret_user
        account = api_manager.user_steps.create_account(user)
        credit = api_manager.user_steps.credit_request(user, account.id, 5000, 12)
        api_manager.user_steps.deposit(user, account.id, 5000)
        api_manager.user_steps.credit_repay(user, credit.creditId, account.id, 5000)
        api_manager.user_steps.credit_repay_conflict(user, credit.creditId, account.id, 5000)

    def test_credit_repay_partial_should_fail(self, api_manager, credit_secret_user):
        user = credit_secret_user
        account = api_manager.user_steps.create_account(user)
        credit = api_manager.user_steps.credit_request(user, account.id, 5000, 12)
        api_manager.user_steps.deposit(user, account.id, 5000)
        api_manager.user_steps.credit_repay_unprocessable(user, credit.creditId, account.id, 1000)