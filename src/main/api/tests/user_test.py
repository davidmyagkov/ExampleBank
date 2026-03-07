import pytest
from src.main.api.models.create_user_request import CreateUserRequest


@pytest.mark.api
class TestCreateUser:
    def test_create_user_valid(self, api_manager, new_user_request):
        response = api_manager.admin_steps.create_user(new_user_request)

        assert new_user_request.username == response.username
        assert new_user_request.role == response.role

    @pytest.mark.parametrize(
        "invalid_user_request",
        [
            CreateUserRequest(username="абв", password="Pas!w0rd", role="ROLE_USER"),
            CreateUserRequest(username="аб", password="Pas!w0rd", role="ROLE_USER"),
            CreateUserRequest(username="абv!", password="Pas!w0rd", role="ROLE_USER"),
            CreateUserRequest(username="David11", password="Pas!w0rд", role="ROLE_USER"),
            CreateUserRequest(username="David12", password="Pas!w0", role="ROLE_USER"),
            CreateUserRequest(username="David13", password="pas!w0rd", role="ROLE_USER"),
            CreateUserRequest(username="David14", password="PAS!W0RD", role="ROLE_USER"),
            CreateUserRequest(username="David15", password="PASW0RD", role="ROLE_USER"),
            CreateUserRequest(username="David16", password="PAS!WORD", role="ROLE_USER"),
        ],
    )
    def test_create_user_invalid(self, api_manager, invalid_user_request):
        api_manager.admin_steps.create_invalid_user(invalid_user_request)

    def test_user_admin(self, api_manager, admin_login_request):
        response = api_manager.admin_steps.login_user(admin_login_request)

        assert admin_login_request.username == response.user.username
        assert response.user.role == "ROLE_ADMIN"

    def test_login_user(self, api_manager, create_user_request):
        response = api_manager.admin_steps.login_user(create_user_request)

        assert create_user_request.username == response.user.username
        assert response.user.role == "ROLE_USER"