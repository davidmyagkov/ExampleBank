import pytest


@pytest.mark.api
class TestCreditSecondActiveForbidden:
    def test_second_credit_should_fail_when_first_active(self, api_manager):
        credit_user = api_manager.admin_steps.create_user_random_credit_secret()

        account1 = api_manager.user_steps.create_account(credit_user)
        account2 = api_manager.user_steps.create_account(credit_user)

        api_manager.user_steps.credit_request(credit_user, account1.id, 5000, 12)
        api_manager.user_steps.credit_request_second_active_fail(credit_user, account2.id, 5000, 12)