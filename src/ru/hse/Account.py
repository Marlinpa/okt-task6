import secrets
from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str):
        self.storage: "Optional[IAccountDataSource]" = None
        self.login = login
        self._private_key: list[str] = [""] * 256
        self.active_session = None

        r = secrets.SystemRandom()
        for i in range(len(self._private_key)):
            self._private_key[i] = f"{r.getrandbits(64)} {r.random()}"

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    @staticmethod
    def _translate_response(
        response: OperationResponse, body_codes: set[int]
    ) -> OperationResponse:
        mapped_codes = {
            OperationResponse.CONNECTION_ERROR: (
                OperationResponse.CONNECTION_ERROR_RESPONSE
            ),
            OperationResponse.INCORRECT_SESSION: (
                OperationResponse.INCORRECT_SESSION_RESPONSE
            ),
            OperationResponse.NOT_LOGGED: (
                OperationResponse.NOT_LOGGED_RESPONSE
            ),
            OperationResponse.UNDEFINED_ERROR: response,
        }
        if response.code in mapped_codes:
            return mapped_codes[response.code]
        if response.code in body_codes and isinstance(response.body, float):
            return OperationResponse(response.code, response.body)
        return OperationResponse(
            OperationResponse.INCORRECT_RESPONSE, response
        )

    def withdraw(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.withdraw(
            self.login, self.active_session, amount
        )
        return self._translate_response(
            response, {OperationResponse.NO_MONEY, OperationResponse.SUCCEED}
        )

    def deposit(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.deposit(
            self.login, self.active_session, amount
        )
        return self._translate_response(response, {OperationResponse.SUCCEED})

    def get_balance(self) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.get_balance(self.login, self.active_session)
        return self._translate_response(response, {OperationResponse.SUCCEED})

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data
