import pytest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_second_active_data import CreditSecondActiveData
from src.main.api.models.role_user_two_accounts import RoleUserTwoAccounts


@pytest.fixture
def user(api_manager) -> CreateUserRequest:
    user = RandomModelGenerator.generate(CreateUserRequest)
    user.role = "ROLE_USER"
    api_manager.admin_steps.create_user(user)
    return user


@pytest.fixture
def credit_user(api_manager) -> CreateUserRequest:
    user = RandomModelGenerator.generate(CreateUserRequest)
    user.role = "ROLE_CREDIT_SECRET"
    api_manager.admin_steps.create_user(user)
    return user


@pytest.fixture
def account(api_manager, user):
    return api_manager.user_steps.create_account(user)


@pytest.fixture
def account2(api_manager, user):
    account1 = api_manager.user_steps.create_account(user)
    account2 = api_manager.user_steps.create_account(user)
    return account1, account2


@pytest.fixture
def account2_money(api_manager, user):
    account1 = api_manager.user_steps.create_account(user)
    account2 = api_manager.user_steps.create_account(user)
    api_manager.user_steps.deposit(user, account1.id, 2000)
    return account1, account2


@pytest.fixture
def foreign_acc_money(api_manager):
    foreign_user = api_manager.admin_steps.create_user_random_role_user()
    foreign_account = api_manager.user_steps.create_account(foreign_user)
    api_manager.user_steps.deposit(foreign_user, foreign_account.id, 1000)
    return foreign_user, foreign_account


@pytest.fixture
def active_credit(api_manager, credit_user):
    account = api_manager.user_steps.create_account(credit_user)
    credit = api_manager.user_steps.credit_request(credit_user, account.id, 5000, 12)
    return credit_user, account, credit


@pytest.fixture
def repaid_credit(api_manager, active_credit):
    user, account, credit = active_credit
    api_manager.user_steps.deposit(user, account.id, 5000)
    api_manager.user_steps.credit_repay(user, credit.creditId, account.id, 5000)
    return user, account, credit


@pytest.fixture
def role_user_two_accounts(api_manager, create_user_request) -> RoleUserTwoAccounts:
    user = create_user_request
    account1 = api_manager.user_steps.create_account(user)
    account2 = api_manager.user_steps.create_account(user)
    return RoleUserTwoAccounts(user=user, account1=account1, account2=account2)


@pytest.fixture
def credit_user_with_two_accounts_and_active_credit(api_manager, credit_user) -> CreditSecondActiveData:
    user = credit_user

    account1 = api_manager.user_steps.create_account(user)
    account2 = api_manager.user_steps.create_account(user)

    credit = api_manager.user_steps.credit_request(user, account1.id, 5000, 12)

    return CreditSecondActiveData(
        user=user,
        first_account=account1,
        second_account=account2,
        first_credit=credit
    )

@pytest.fixture
def create_user_request(user):
    return user