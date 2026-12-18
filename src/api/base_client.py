import json
import logging

import allure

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
        body = kwargs.get("json", kwargs.get("data", ""))
        # Each request is a step in the Allure report, with what was sent and what came back.
        with allure.step(f"{method} {path}"):
            if body:
                allure.attach(json.dumps(_hide_passwords(body), indent=2, default=str), "request body", allure.attachment_type.JSON)
            response = self.session.request(method, f"{self.base_url}{path}", **kwargs)
            _attach_response(response)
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


def _attach_response(response: requests.Response):
    name = f"response {response.status_code}"
    try:
        allure.attach(json.dumps(response.json(), indent=2), name, allure.attachment_type.JSON)
    except ValueError:
        allure.attach(response.text[:5000], name, allure.attachment_type.TEXT)


def _hide_passwords(body):
    """Reports get shared, so password fields are masked (they are still sent as-is)."""
    if isinstance(body, dict):
        return {k: "***" if "password" in k.lower() else v for k, v in body.items()}
    return body
