from http import HTTPStatus
import pytest


@pytest.mark.api
class TestDeposit:
    def test_ok(self, api_manager, deposit_data):
        data = deposit_data

        api_manager.user_steps.deposit(data.user, data.account.id, data.deposit_amount)

        history = api_manager.user_steps.get_transactions(data.user, data.account.id)
        assert history.balance == data.deposit_amount

        api_manager.user_steps.assert_transaction_in_history(
            transactions_response=history,
            transaction_type="deposit",
            amount=data.deposit_amount,
            to_account_id=data.account.id,
        )

    @pytest.mark.parametrize("amount", [999, 9001])
    def test_out_of_range(self, api_manager, user, account, amount):
        api_manager.user_steps.deposit_fail(
            user,
            account.id,
            amount,
            expected_statuses=[
                HTTPStatus.BAD_REQUEST,
                HTTPStatus.UNPROCESSABLE_ENTITY,
                HTTPStatus.CONFLICT,
            ],
        )