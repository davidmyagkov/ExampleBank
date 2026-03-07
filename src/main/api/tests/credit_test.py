import pytest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest


@pytest.mark.api
class TestCredit:
    def test_request_ok(self, api_manager, active_credit):
        data = active_credit

        history = api_manager.user_steps.credit_history(data.user)
        assert any(c.accountId == data.account.id and c.amount == data.request.amount for c in history.credits)

    def test_request_forbidden(self, api_manager, user, account):
        request = CreditRequest(accountId=account.id, amount=5000, termMonths=12)
        api_manager.user_steps.credit_request_forbidden(user, request)

    def test_second_active_fail(self, api_manager, credit_user_with_two_accounts_and_active_credit):
        data = credit_user_with_two_accounts_and_active_credit
        api_manager.user_steps.credit_request_second_active_fail(data.user, data.second_request)

    def test_repay_full_once(self, api_manager, repaid_credit):
        data = repaid_credit
        api_manager.user_steps.credit_repay_conflict(data.user, data.repay_request)

    def test_repay_partial_fail(self, api_manager, active_credit):
        data = active_credit

        api_manager.user_steps.deposit(data.user, data.account.id, data.request.amount)

        partial_repay_request = CreditRepayRequest(
            creditId=data.credit.creditId,
            accountId=data.account.id,
            amount=1000,
        )
        api_manager.user_steps.credit_repay_unprocessable(data.user, partial_repay_request)

    def test_credit_request_success(self, api_manager, active_credit):
        data = active_credit

        history = api_manager.user_steps.credit_history(data.user)
        assert any(c.accountId == data.account.id and c.amount == data.request.amount for c in history.credits)

        transactions = api_manager.user_steps.get_transactions(data.user, data.account.id)
        assert transactions.balance == data.request.amount

        api_manager.user_steps.assert_transaction_in_history(
            transactions_response=transactions,
            transaction_type="credit_issuance",
            amount=data.request.amount,
            to_account_id=data.account.id,
        )