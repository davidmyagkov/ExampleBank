import pytest

@pytest.mark.api
class TestTransfer:
    def test_transfer_between_own_accounts(self, api_manager, create_user_request):
        account1 = api_manager.user_steps.create_account(create_user_request)
        account2 = api_manager.user_steps.create_account(create_user_request)

        api_manager.user_steps.deposit(create_user_request, account1.id, 2000)
        api_manager.user_steps.transfer(create_user_request, account1.id, account2.id, 500)

        transfer1 = api_manager.user_steps.get_transactions(create_user_request, account1.id)
        transfer2 = api_manager.user_steps.get_transactions(create_user_request, account2.id)

        assert transfer1.balance == 1500
        assert transfer2.balance == 500

        assert any(t.type == "transfer_out" for t in transfer1.transactions)
        assert any(t.type == "transfer_in" for t in transfer2.transactions)