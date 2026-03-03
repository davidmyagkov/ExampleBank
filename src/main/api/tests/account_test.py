import pytest


@pytest.mark.api
class TestAccounts:
    def test_create_account(self, api_manager, create_user_request):
        account = api_manager.user_steps.create_account(create_user_request)
        assert account.balance == 0

    def test_create_only_two_accounts(self, api_manager, role_user_two_accounts):
        user, _, _ = role_user_two_accounts
        api_manager.user_steps.create_account_conflict(user)
