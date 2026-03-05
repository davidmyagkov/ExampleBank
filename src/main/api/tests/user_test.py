import pytest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest


@pytest.mark.api
class TestCreateUser:
    @pytest.mark.parametrize(
        "create_user_request",
        [RandomModelGenerator.generate(CreateUserRequest)],
    )

    def test_create_user_valid(self, api_manager, create_user_request):
        response = api_manager.admin_steps.create_user(create_user_request)

        assert create_user_request.username == response.username
        assert create_user_request.role == response.role

    @pytest.mark.parametrize(
        "username,password",
        [
            ("абв", "Pas!w0rd"),
            ("аб", "Pas!w0rd"),
            ("абv!", "Pas!w0rd"),
            ("David11", "Pas!w0rд"),
            ("David12", "Pas!w0"),
            ("David13", "pas!w0rd"),
            ("David14", "PAS!W0RD"),
            ("David15", "PASW0RD"),
            ("David16", "PAS!WORD"),
        ]
    )
    def test_create_user_invalid(self, username, password, api_manager):
        create_user_request = CreateUserRequest(username=username, password=password, role="ROLE_USER")
        api_manager.admin_steps.create_invalid_user(create_user_request)

    def test_user_admin(self, api_manager):
        login_user_request = LoginUserRequest(username="admin", password="123456")
        response = api_manager.admin_steps.login_user(login_user_request)
        assert login_user_request.username == response.user.username
        assert response.user.role == "ROLE_ADMIN"

    def test_login_user(self, api_manager, create_user_request):
        response = api_manager.admin_steps.login_user(create_user_request)
        assert create_user_request.username == response.user.username
        assert response.user.role == "ROLE_USER"