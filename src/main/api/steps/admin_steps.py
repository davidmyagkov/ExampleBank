from http import HTTPStatus

from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.spec.request_specs import RequestSpecs
from src.main.api.spec.response_specs import ResponseSpecs
from src.main.api.steps.base_steps import BaseSteps
from src.main.api.foundation.endpoint import Endpoint



class AdminSteps(BaseSteps):

    def _post_admin_raw(self, endpoint, model):
        return CrudRequester(
            request_spec=RequestSpecs.auth_headers(username="admin", password="123456"),
            endpoint=endpoint,
            response_spec=lambda r: r,
        ).post(model)

    def _admin_login_refresh(self):
        self.login_user(LoginUserRequest(username="admin", password="123456"))

    def create_user(self, create_user_request: CreateUserRequest):
        response = self._post_admin_raw(Endpoint.ADMIN_CREATE_USER, create_user_request)

        if response.status_code == HTTPStatus.UNAUTHORIZED:
            self._admin_login_refresh()
            response = self._post_admin_raw(Endpoint.ADMIN_CREATE_USER, create_user_request)

        assert response.status_code == HTTPStatus.OK, response.text
        created = Endpoint.ADMIN_CREATE_USER.value.response_model.model_validate(response.json())

        self.created_obj.append(created)
        return created

    def delete_user(self, user_id: int):
        response = CrudRequester(
            RequestSpecs.auth_headers(username="admin", password="123456"),
            Endpoint.ADMIN_DELETE_USER,
            response_spec=lambda r: r,  # проверим сами, чтобы перехватить 401
        ).delete(user_id)

        if response.status_code == HTTPStatus.UNAUTHORIZED:
            response = CrudRequester(
                RequestSpecs.auth_headers(username="admin", password="123456"),
                Endpoint.ADMIN_DELETE_USER,
                response_spec=lambda r: r,
            ).delete(user_id)

        ResponseSpecs.request_ok()(response)

    def create_invalid_user(self, create_user_request: CreateUserRequest):
        CrudRequester(
            RequestSpecs.auth_headers(username="admin", password="123456"),
            Endpoint.ADMIN_CREATE_USER,
            ResponseSpecs.request_bad()
        ).post(create_user_request)

    def login_user(self, login_user_request: LoginUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.unauth_headers(),
            Endpoint.LOGIN_USER,
            ResponseSpecs.request_ok()
        ).post(login_user_request)
        return response

    def create_user_random_role_user(self) -> CreateUserRequest:
        user = RandomModelGenerator.generate(CreateUserRequest)
        user.role = "ROLE_USER"
        self.create_user(user)
        return user

    def create_user_random_credit_secret(self) -> CreateUserRequest:
        user = RandomModelGenerator.generate(CreateUserRequest)
        user.role = "ROLE_CREDIT_SECRET"
        self.create_user(user)
        return user