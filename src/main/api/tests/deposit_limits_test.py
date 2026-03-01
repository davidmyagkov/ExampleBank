import pytest
from http import HTTPStatus


@pytest.mark.api
class TestDepositLimits:
    @pytest.mark.parametrize("amount", [999, 9001])
    def test_deposit_out_of_range_should_fail(self, api_manager, create_user_request, amount):
        user = create_user_request
        acc = api_manager.user_steps.create_account(user)

        api_manager.user_steps.deposit_fail(
            user, acc.id, amount,
            expected_statuses=[HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY, HTTPStatus.CONFLICT]
        )