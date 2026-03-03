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