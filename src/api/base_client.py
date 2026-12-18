import logging

import requests

from src.config import TIMEOUT

log = logging.getLogger("api")


class BaseClient:
    """Thin wrapper around requests.Session: base URL, timeout and logging in one place.

    Every request and response is logged, so a failing test shows exactly what was sent.
    """

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        kwargs.setdefault("timeout", TIMEOUT)
        response = self.session.request(method, f"{self.base_url}{path}", **kwargs)
        body = kwargs.get("json", kwargs.get("data", ""))
        log.info("%s %s %s -> %s %s", method, path, body or "", response.status_code, response.text[:300])
        return response

    def get(self, path: str, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs):
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs):
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs):
        return self.request("DELETE", path, **kwargs)
