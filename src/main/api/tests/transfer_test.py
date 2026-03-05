from http import HTTPStatus
import pytest


@pytest.mark.api
class TestTransfer:
    def test_ok(self, api_manager, user, account2_money):
        account1, account2 = account2_money
        api_manager.user_steps.transfer(user, account1.id, account2.id, 500)
        transaction1 = api_manager.user_steps.get_transactions(user, account1.id)
        transaction2 = api_manager.user_steps.get_transactions(user, account2.id)
        assert transaction1.balance == 1500 and transaction2.balance == 500
        assert any(t.type == "transfer_out" for t in transaction1.transactions)
        assert any(t.type == "transfer_in" for t in transaction2.transactions)

    @pytest.mark.parametrize("amount", [499, 10001])
    def test_amount_out_of_range(self, api_manager, user, account2_money, amount):
        account1, account2 = account2_money
        api_manager.user_steps.transfer_fail(
            user, account1.id, account2.id, amount,
            expected_statuses=[HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY, HTTPStatus.CONFLICT]
        )

    def test_more_than_balance(self, api_manager, user, account2):
        account1, account2 = account2
        api_manager.user_steps.deposit(user, account1.id, 1000)
        before = api_manager.user_steps.get_transactions(user, account1.id).balance
        api_manager.user_steps.transfer_fail(
            user, account1.id, account2.id, 9999,
            expected_statuses=[HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY, HTTPStatus.CONFLICT]
        )
        after = api_manager.user_steps.get_transactions(user, account1.id).balance
        assert after == before

    def test_foreign_from_denied(self, api_manager, user, account, foreign_acc_money):
        _, foreign_acc = foreign_acc_money
        api_manager.user_steps.transfer_fail(
            user, foreign_acc.id, account.id, 500,
            expected_statuses=[HTTPStatus.FORBIDDEN, HTTPStatus.NOT_FOUND]
        )

    def test_transfer_between_own_accounts(self, api_manager, create_user_request):
        user = create_user_request

        deposit_amount = 2000
        transfer_amount = 500

        source_account = api_manager.user_steps.create_account(user)
        target_account = api_manager.user_steps.create_account(user)

        api_manager.user_steps.deposit(user, source_account.id, deposit_amount)
        api_manager.user_steps.transfer(user, source_account.id, target_account.id, transfer_amount)

        source_history = api_manager.user_steps.get_transactions(user, source_account.id)
        target_history = api_manager.user_steps.get_transactions(user, target_account.id)

        assert source_history.balance == deposit_amount - transfer_amount
        assert target_history.balance == transfer_amount

        api_manager.user_steps.assert_transaction_in_history(
            transactions_response=source_history,
            transaction_type="transfer_out",
            amount=-transfer_amount,  # списание в истории отрицательное
            from_account_id=source_account.id,
            to_account_id=target_account.id,
        )

        api_manager.user_steps.assert_transaction_in_history(
            transactions_response=target_history,
            transaction_type="transfer_in",
            amount=transfer_amount,
            from_account_id=source_account.id,
            to_account_id=target_account.id,
        )