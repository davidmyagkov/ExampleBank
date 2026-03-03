from typing import Iterable

from requests import Response
from http import HTTPStatus


class ResponseSpecs:
    @staticmethod
    def request_ok():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.OK, response.text
        return confirm

    @staticmethod
    def request_created():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.CREATED, response.text
        return confirm

    @staticmethod
    def request_bad():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.BAD_REQUEST, response.text
        return confirm

    @staticmethod
    def request_forbidden():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.FORBIDDEN, response.text
        return confirm

    @staticmethod
    def request_conflict():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.CONFLICT, response.text
        return confirm

    @staticmethod
    def request_bad_or_conflict():
        def confirm(response: Response):
            assert response.status_code in (HTTPStatus.BAD_REQUEST, HTTPStatus.CONFLICT), response.text
        return confirm

    @staticmethod
    def request_unprocessable():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY, response.text
        return confirm

    @staticmethod
    def request_statuses(*statuses: HTTPStatus):
        allowed = {s.value for s in statuses}
        def confirm(response: Response):
            assert response.status_code in allowed, response.text
        return confirm

    @staticmethod
    def request_unprocessable_entity():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY, response.text
        return confirm

    @staticmethod
    def request_not_found():
        def confirm(response: Response):
            assert response.status_code == HTTPStatus.NOT_FOUND, response.text
        return confirm

    @staticmethod
    def request_status_in(*statuses: HTTPStatus):
        allowed = {s.value if isinstance(s, HTTPStatus) else int(s) for s in statuses}

        def confirm(response: Response):
            assert response.status_code in allowed, response.text

        return confirm