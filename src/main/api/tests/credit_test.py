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

    def test_second_active_fail(self, api_manager, credit_user_with_two_accounts_and_active_credit):
        data = credit_user_with_two_accounts_and_active_credit
        api_manager.user_steps.credit_request_second_active_fail(
            data.user,
            data.second_account.id,
            5000,
            12
        )

    def test_repay_full_once(self, api_manager, repaid_credit):
        user, account, credit = repaid_credit
        api_manager.user_steps.credit_repay_conflict(user, credit.creditId, account.id, 5000)

    def test_repay_partial_fail(self, api_manager, active_credit):
        user, account, credit = active_credit
        api_manager.user_steps.deposit(user, account.id, 5000)
        api_manager.user_steps.credit_repay_unprocessable(user, credit.creditId, account.id, 1000)

    def test_credit_request_success(self, api_manager, active_credit):
        user, account, _ = active_credit
        history = api_manager.user_steps.credit_history(user)
        assert any(c.accountId == account.id and c.amount == 5000 for c in history.credits)
        transaction = api_manager.user_steps.get_transactions(user, account.id)

        assert transaction.balance == 5000
        assert any(
            t.type == "credit_issuance"
            and float(t.amount) == 5000
            and t.toAccountId == account.id
            for t in transaction.transactions
        )
