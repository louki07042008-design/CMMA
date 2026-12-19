import os

import requests


API_BASE_URL = os.environ.get("RECALLX_API_URL", "http://127.0.0.1:8000").rstrip("/")
REQUEST_TIMEOUT = 8


class BackendError(RuntimeError):
    """Raised when the local RecallX API cannot serve a frontend request."""


def api_request(method: str, path: str, **kwargs):
    url = f"{API_BASE_URL}/{path.lstrip('/')}"
    try:
        response = requests.request(
            method,
            url,
            timeout=REQUEST_TIMEOUT,
            **kwargs,
        )
    except requests.RequestException as exc:
        raise BackendError(
            "The RecallX backend is not reachable. Start it with "
            "`uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`."
        ) from exc

    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", "The backend rejected the request.")
        except (ValueError, AttributeError):
            detail = "The backend rejected the request."
        raise BackendError(str(detail))
    if response.status_code == 204:
        return None
    try:
        return response.json()
    except ValueError as exc:
        raise BackendError("The backend returned an unreadable response.") from exc


def api_get(path: str, params: dict | None = None):
    return api_request("GET", path, params=params)


def api_post(path: str, json: dict | None = None, **kwargs):
    return api_request("POST", path, json=json, **kwargs)


def api_put(path: str, json: dict | None = None):
    return api_request("PUT", path, json=json)


def api_delete(path: str):
    return api_request("DELETE", path)
