import pytest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest


@pytest.fixture
def create_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return user_request

@pytest.fixture
def credit_secret_user(api_manager) -> CreateUserRequest:
    user = RandomModelGenerator.generate(CreateUserRequest)
    user.role = "ROLE_CREDIT_SECRET"
    created_user = api_manager.admin_steps.create_user(user)
    return user