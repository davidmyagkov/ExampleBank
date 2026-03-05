from http import HTTPStatus
import pytest


@pytest.mark.api
class TestDeposit:
    def test_ok(self, api_manager, user, account):
        api_manager.user_steps.deposit(user, account.id, 1000)
        transaction = api_manager.user_steps.get_transactions(user, account.id)
        assert transaction.balance >= 1000
        assert any(t.type == "deposit" for t in transaction.transactions)

    @pytest.mark.parametrize("amount", [999, 9001])
    def test_out_of_range(self, api_manager, user, account, amount):
        api_manager.user_steps.deposit_fail(
            user, account.id, amount,
            expected_statuses=[HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY, HTTPStatus.CONFLICT]
        )

    def test_deposit_increases_balance(self, api_manager, create_user_request):
        user = create_user_request
        account = api_manager.user_steps.create_account(user)

        deposit_amount = 1000
        api_manager.user_steps.deposit(user, account.id, deposit_amount)

        history = api_manager.user_steps.get_transactions(user, account.id)
        assert history.balance == deposit_amount

        api_manager.user_steps.assert_transaction_in_history(
            transactions_response=history,
            transaction_type="deposit",
            amount=deposit_amount,
            to_account_id=account.id,
        )

    @pytest.mark.parametrize("amount", [999, 9001])
    def test_deposit_out_of_range_should_fail(self, api_manager, create_user_request, amount):
        user = create_user_request
        account = api_manager.user_steps.create_account(user)

        api_manager.user_steps.deposit_fail(
            user, account.id, amount,
            expected_statuses=[HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY, HTTPStatus.CONFLICT],
        )