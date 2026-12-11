import socket
import time
import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url

    @staticmethod
    def _post(url: str, **kwargs):
        session = requests.Session()
        session.trust_env = False
        for attempt in range(20):
            response = session.post(url, **kwargs)
            if response.status_code != 404 or attempt == 19:
                return response
            time.sleep(0.1)
        raise RuntimeError("HTTP request retry loop did not return a response")

    def withdraw(
        self, login: str, session: int, balance: float
    ) -> OperationResponse:
        # Формируем JSON-тело запроса словарём для корректности.
        json_body = {"login": login, "session": session, "amount": balance}
        headers = {"Content-Type": "application/json"}
        try:
            response = self._post(
                f"{self.connection_uri}/account/withdraw",
                json=json_body,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(
                OperationResponse.CONNECTION_ERROR, str(ce)
            )
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def deposit(
        self, login: str, session: int, balance: float
    ) -> OperationResponse:
        json_body = {"login": login, "session": session, "amount": balance}
        headers = {"Content-Type": "application/json"}
        try:
            response = self._post(
                f"{self.connection_uri}/account/deposit",
                json=json_body,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(
                OperationResponse.CONNECTION_ERROR, str(ce)
            )
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def get_balance(self, login: str, session: int) -> OperationResponse:
        json_body = {"login": login, "session": session}
        headers = {"Content-Type": "application/json"}
        try:
            response = self._post(
                f"{self.connection_uri}/account/balance",
                json=json_body,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(
                OperationResponse.CONNECTION_ERROR, str(ce)
            )
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def register(self, login: str, password: str) -> OperationResponse:
        data = {"login": login, "password": password}
        headers = {"Content-Type": "application/json"}
        try:
            response = self._post(
                f"{self.connection_uri}/register",
                json=data,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(
                OperationResponse.CONNECTION_ERROR, str(ce)
            )
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def ping_server(self, host: str) -> bool:
        return self.ping(host, 1)

    def ping(self, host: str, retry_count: int) -> bool:
        for _ in range(max(retry_count, 1)):
            try:
                with socket.create_connection((host, 80), timeout=1):
                    return True
            except OSError:
                pass
        return False

    def login(self, login: str, password: str) -> OperationResponse:
        data = {"login": login, "password": password}
        headers = {"Content-Type": "application/json"}

        try:
            response = self._post(
                f"{self.connection_uri}/login",
                json=data,
                headers=headers,
                timeout=10,
            )

            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(
                OperationResponse.CONNECTION_ERROR, str(ce)
            )
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    def logout(self, login: str, active_session: int) -> OperationResponse:
        json_body = {"login": login, "session": active_session}
        headers = {"Content-Type": "application/json"}
        try:
            response = self._post(
                f"{self.connection_uri}/account/logout",
                json=json_body,
                headers=headers,
                timeout=10,
            )

            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(
                OperationResponse.CONNECTION_ERROR, str(ce)
            )
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))
