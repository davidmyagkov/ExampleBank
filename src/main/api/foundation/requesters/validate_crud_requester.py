from http import HTTPStatus
from typing import Optional
import allure
from src.main.api.configs.config import Config
from src.main.api.foundation.http_requester import HttpRequester
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.models.base_model import BaseModel


class ValidateCrudRequester(HttpRequester):
    def __init__(self, request_spec, endpoint, response_spec):
        super().__init__(request_spec, endpoint, response_spec)
        self.crud_requester = CrudRequester(
            request_spec=request_spec,
            endpoint=endpoint,
            response_spec=response_spec
        )

    @staticmethod
    def _is_success(status_code: int) -> bool:
        return 200 <= status_code < 300

    def _attach_validation(self, method: str, response) -> Optional[type]:
        response_model = self.endpoint.value.response_model

        with allure.step(f"{method} {Config.fetch('backendUrl')}{self.endpoint.value.url}"):
            allure.attach(
                str(response.status_code),
                name="HTTP status",
                attachment_type=allure.attachment_type.TEXT
            )
            try:
                allure.attach(
                    response.text,
                    name="Response body",
                    attachment_type=allure.attachment_type.JSON
                )
            except Exception:
                allure.attach(
                    str(response.text),
                    name="Response body",
                    attachment_type=allure.attachment_type.TEXT
                )

            if response_model is None:
                allure.attach(
                    "Response model is None (negative/empty contract endpoint). Skip model validation.",
                    name="Validation",
                    attachment_type=allure.attachment_type.TEXT
                )
                return None

            allure.attach(
                f"Validated response model: {response_model.__name__}",
                name="Validation",
                attachment_type=allure.attachment_type.TEXT
            )

        return response_model

    def post(self, model: Optional[BaseModel] = None) -> Optional[BaseModel]:
        response = self.crud_requester.post(model)
        self.response_spec(response)

        response_model = self._attach_validation("POST", response)
        if response_model is None:
            return None

        # важно: не валидируем модель на 4xx/5xx
        if not self._is_success(response.status_code):
            return None

        return response_model.model_validate(response.json())

    def get(self, path_suffix: str = "") -> Optional[BaseModel]:
        response = self.crud_requester.get(path_suffix)
        self.response_spec(response)

        response_model = self._attach_validation("GET", response)
        if response_model is None:
            return None

        if not self._is_success(response.status_code):
            return None

        return response_model.model_validate(response.json())

    def delete(self, user_id: int) -> Optional[BaseModel]:
        response = self.crud_requester.delete(user_id)
        self.response_spec(response)

        response_model = self._attach_validation("DELETE", response)
        if response_model is None:
            return None

        if not self._is_success(response.status_code):
            return None

        return response_model.model_validate(response.json())