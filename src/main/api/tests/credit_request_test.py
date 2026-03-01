import pytest

@pytest.mark.api
class TestCreditRequest:

    def test_credit_request_success(self, api_manager, credit_secret_user):
        account = api_manager.user_steps.create_account(credit_secret_user)

        credit = api_manager.user_steps.credit_request(
            credit_secret_user,
            account.id,
            5000,
            12
        )

        history = api_manager.user_steps.credit_history(credit_secret_user)

        assert any(
            item.creditId == credit.creditId
            and item.accountId == account.id
            and item.amount == 5000
            for item in history.credits
        )