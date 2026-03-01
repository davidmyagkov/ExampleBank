import pytest
from http import HTTPStatus


@pytest.mark.api
class TestTransferAccessControl:
    def test_transfer_from_foreign_account_should_fail(self, api_manager, create_user_request):
        requester = create_user_request
        foreign_owner = api_manager.admin_steps.create_user_random_role_user()

        requester_acc = api_manager.user_steps.create_account(requester)
        foreign_acc = api_manager.user_steps.create_account(foreign_owner)
        api_manager.user_steps.deposit(foreign_owner, foreign_acc.id, 1000)

        api_manager.user_steps.transfer_fail(
            requester,
            from_account_id=foreign_acc.id,
            to_account_id=requester_acc.id,
            amount=500,
            expected_statuses=[HTTPStatus.FORBIDDEN, HTTPStatus.NOT_FOUND]
        )