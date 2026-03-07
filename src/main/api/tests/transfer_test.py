from http import HTTPStatus
import pytest


@pytest.mark.api
class TestTransfer:
    def test_ok(self, api_manager, prepared_transfer):
        data = prepared_transfer

        api_manager.user_steps.transfer(
            data.user,
            data.source_account.id,
            data.target_account.id,
            data.transfer_amount,
        )

        source_history = api_manager.user_steps.get_transactions(data.user, data.source_account.id)
        target_history = api_manager.user_steps.get_transactions(data.user, data.target_account.id)

        assert source_history.balance == data.deposit_amount - data.transfer_amount
        assert target_history.balance == data.transfer_amount

        api_manager.user_steps.assert_transaction_in_history(
            transactions_response=source_history,
            transaction_type="transfer_out",
            amount=-data.transfer_amount,
            from_account_id=data.source_account.id,
            to_account_id=data.target_account.id,
        )

        api_manager.user_steps.assert_transaction_in_history(
            transactions_response=target_history,
            transaction_type="transfer_in",
            amount=data.transfer_amount,
            from_account_id=data.source_account.id,
            to_account_id=data.target_account.id,
        )

    @pytest.mark.parametrize("amount", [499, 10001])
    def test_amount_out_of_range(self, api_manager, prepared_transfer, amount):
        data = prepared_transfer

        api_manager.user_steps.transfer_fail(
            data.user,
            data.source_account.id,
            data.target_account.id,
            amount,
            expected_statuses=[
                HTTPStatus.BAD_REQUEST,
                HTTPStatus.UNPROCESSABLE_ENTITY,
                HTTPStatus.CONFLICT,
            ],
        )

    def test_more_than_balance(self, api_manager, prepared_transfer):
        data = prepared_transfer

        balance_before = api_manager.user_steps.get_transactions(data.user, data.source_account.id).balance

        api_manager.user_steps.transfer_fail(
            data.user,
            data.source_account.id,
            data.target_account.id,
            9999,
            expected_statuses=[
                HTTPStatus.BAD_REQUEST,
                HTTPStatus.UNPROCESSABLE_ENTITY,
                HTTPStatus.CONFLICT,
            ],
        )

        balance_after = api_manager.user_steps.get_transactions(data.user, data.source_account.id).balance
        assert balance_after == balance_before

    def test_foreign_from_denied(self, api_manager, user, account, foreign_acc_money):
        _, foreign_account = foreign_acc_money

        api_manager.user_steps.transfer_fail(
            user,
            foreign_account.id,
            account.id,
            500,
            expected_statuses=[HTTPStatus.FORBIDDEN, HTTPStatus.NOT_FOUND],
        )