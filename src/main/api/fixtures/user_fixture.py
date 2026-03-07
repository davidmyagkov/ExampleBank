import pytest

from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_active_data import ActiveCreditData
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_second_active_data import CreditSecondActiveData
from src.main.api.models.deposit_data import DepositData
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.repaid_credit_data import RepaidCreditData
from src.main.api.models.role_user_two_accounts import RoleUserTwoAccounts
from src.main.api.models.transfer_data import TransferData


@pytest.fixture
def user(api_manager) -> CreateUserRequest:
    new_user = RandomModelGenerator.generate(CreateUserRequest)
    new_user.role = "ROLE_USER"
    api_manager.admin_steps.create_user(new_user)
    return new_user


@pytest.fixture
def credit_user(api_manager) -> CreateUserRequest:
    new_user = RandomModelGenerator.generate(CreateUserRequest)
    new_user.role = "ROLE_CREDIT_SECRET"
    api_manager.admin_steps.create_user(new_user)
    return new_user


@pytest.fixture
def create_user_request(user) -> CreateUserRequest:
    return user


@pytest.fixture
def account(api_manager, user):
    return api_manager.user_steps.create_account(user)


@pytest.fixture
def role_user_two_accounts(api_manager, user) -> RoleUserTwoAccounts:
    first_account = api_manager.user_steps.create_account(user)
    second_account = api_manager.user_steps.create_account(user)

    return RoleUserTwoAccounts(
        user=user,
        account1=first_account,
        account2=second_account,
    )


@pytest.fixture
def prepared_transfer(api_manager, user) -> TransferData:
    deposit_amount = 2000
    transfer_amount = 500

    source_account = api_manager.user_steps.create_account(user)
    target_account = api_manager.user_steps.create_account(user)

    api_manager.user_steps.deposit(user, source_account.id, deposit_amount)

    return TransferData(
        user=user,
        source_account=source_account,
        target_account=target_account,
        deposit_amount=deposit_amount,
        transfer_amount=transfer_amount,
    )


@pytest.fixture
def foreign_acc_money(api_manager):
    foreign_user = api_manager.admin_steps.create_user_random_role_user()
    foreign_account = api_manager.user_steps.create_account(foreign_user)
    api_manager.user_steps.deposit(foreign_user, foreign_account.id, 1000)
    return foreign_user, foreign_account


@pytest.fixture
def deposit_data(api_manager, user) -> DepositData:
    deposit_amount = 1000
    account = api_manager.user_steps.create_account(user)

    return DepositData(
        user=user,
        account=account,
        deposit_amount=deposit_amount,
    )


@pytest.fixture
def active_credit(api_manager, credit_user) -> ActiveCreditData:
    account = api_manager.user_steps.create_account(credit_user)
    request = CreditRequest(accountId=account.id, amount=5000, termMonths=12)
    credit = api_manager.user_steps.credit_request(credit_user, request)

    return ActiveCreditData(
        user=credit_user,
        account=account,
        request=request,
        credit=credit,
    )


@pytest.fixture
def repaid_credit(api_manager, active_credit) -> RepaidCreditData:
    data = active_credit

    api_manager.user_steps.deposit(data.user, data.account.id, data.request.amount)

    repay_request = CreditRepayRequest(
        creditId=data.credit.creditId,
        accountId=data.account.id,
        amount=data.request.amount,
    )
    api_manager.user_steps.credit_repay(data.user, repay_request)

    return RepaidCreditData(
        user=data.user,
        account=data.account,
        credit=data.credit,
        repay_request=repay_request,
    )


@pytest.fixture
def credit_user_with_two_accounts_and_active_credit(api_manager, credit_user) -> CreditSecondActiveData:
    first_account = api_manager.user_steps.create_account(credit_user)
    second_account = api_manager.user_steps.create_account(credit_user)

    first_request = CreditRequest(accountId=first_account.id, amount=5000, termMonths=12)
    first_credit = api_manager.user_steps.credit_request(credit_user, first_request)

    second_request = CreditRequest(accountId=second_account.id, amount=5000, termMonths=12)

    return CreditSecondActiveData(
        user=credit_user,
        first_account=first_account,
        second_account=second_account,
        first_credit=first_credit,
        second_request=second_request,
    )


@pytest.fixture
def new_user_request() -> CreateUserRequest:
    return RandomModelGenerator.generate(CreateUserRequest)


@pytest.fixture
def admin_login_request() -> LoginUserRequest:
    return LoginUserRequest(username="admin", password="123456")