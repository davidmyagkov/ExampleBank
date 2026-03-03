import pytest


@pytest.mark.api
class TestCredit:
    def test_request_ok(self, api_manager, credit_user):
        account = api_manager.user_steps.create_account(credit_user)
        api_manager.user_steps.credit_request(credit_user, account.id, 5000, 12)
        history = api_manager.user_steps.credit_history(credit_user)
        assert any(c.accountId == account.id and c.amount == 5000 for c in history.credits)

    def test_request_forbidden(self, api_manager, user, account):
        api_manager.user_steps.credit_request_forbidden(user, account.id, 5000, 12)

    def test_second_active_fail(self, api_manager, credit_user):
        account1 = api_manager.user_steps.create_account(credit_user)
        account2 = api_manager.user_steps.create_account(credit_user)
        api_manager.user_steps.credit_request(credit_user, account1.id, 5000, 12)
        api_manager.user_steps.credit_request_second_active_fail(credit_user, account2.id, 5000, 12)

    def test_repay_full_once(self, api_manager, repaid_credit):
        user, account, credit = repaid_credit
        api_manager.user_steps.credit_repay_conflict(user, credit.creditId, account.id, 5000)

    def test_repay_partial_fail(self, api_manager, active_credit):
        user, account, credit = active_credit
        api_manager.user_steps.deposit(user, account.id, 5000)
        api_manager.user_steps.credit_repay_unprocessable(user, credit.creditId, account.id, 1000)