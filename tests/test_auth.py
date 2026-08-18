"""Tests for the auth layer (PR-2).

A minimal probe FastAPI app is created inside this module to exercise
require_auth without a real production route existing yet.
"""

import pytest
from fastapi import Depends, FastAPI, HTTPException
from httpx import ASGITransport, AsyncClient

from cpu_yolo_openai.api.app import app as production_app
from cpu_yolo_openai.api.dependencies import openai_http_exception_handler, require_auth
from cpu_yolo_openai.auth import extract_bearer_token, get_expected_key, verify_token

# ---------------------------------------------------------------------------
# Probe app — a single guarded route used by integration tests
# ---------------------------------------------------------------------------

probe_app = FastAPI()
probe_app.add_exception_handler(HTTPException, openai_http_exception_handler)


@probe_app.get("/probe", dependencies=[Depends(require_auth)])
def probe():
    return {"ok": True}


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

VALID_KEY = "test-secret-key-abc123"

_EXPECTED_ERROR = {
    "error": {
        "message": "Invalid API key.",
        "type": "invalid_request_error",
        "code": "invalid_api_key",
        "param": None,
    }
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def probe_client(monkeypatch):
    monkeypatch.setenv("API_KEY", VALID_KEY)
    async with AsyncClient(transport=ASGITransport(app=probe_app), base_url="http://test") as c:
        yield c


@pytest.fixture
async def probe_client_no_key(monkeypatch):
    monkeypatch.delenv("API_KEY", raising=False)
    async with AsyncClient(transport=ASGITransport(app=probe_app), base_url="http://test") as c:
        yield c


@pytest.fixture
async def healthz_client():
    async with AsyncClient(transport=ASGITransport(app=production_app), base_url="http://test") as c:
        yield c


# ---------------------------------------------------------------------------
# Unit tests — auth stdlib functions
# ---------------------------------------------------------------------------


def test_verify_token_correct():
    assert verify_token("abc", "abc") is True


def test_verify_token_wrong():
    assert verify_token("wrong", "abc") is False


def test_verify_token_empty_vs_nonempty():
    assert verify_token("", "abc") is False


def test_extract_bearer_token_valid():
    assert extract_bearer_token("Bearer mytoken") == "mytoken"


def test_extract_bearer_token_missing_header():
    assert extract_bearer_token(None) is None


def test_extract_bearer_token_wrong_scheme():
    assert extract_bearer_token("Basic dXNlcjpwYXNz") is None


def test_extract_bearer_token_empty_token():
    assert extract_bearer_token("Bearer ") is None


def test_extract_bearer_token_no_space():
    assert extract_bearer_token("BearerNoSpace") is None


def test_get_expected_key_unset(monkeypatch):
    monkeypatch.delenv("API_KEY", raising=False)
    assert get_expected_key() is None


def test_get_expected_key_empty(monkeypatch):
    monkeypatch.setenv("API_KEY", "")
    assert get_expected_key() is None


def test_get_expected_key_set(monkeypatch):
    monkeypatch.setenv("API_KEY", "secret")
    assert get_expected_key() == "secret"


# ---------------------------------------------------------------------------
# Integration tests — probe route via require_auth dependency
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_valid_bearer_key_passes(probe_client):
    resp = await probe_client.get("/probe", headers={"Authorization": f"Bearer {VALID_KEY}"})
    assert resp.status_code == 200
    assert resp.json() == {"ok": True}


@pytest.mark.anyio
async def test_missing_authorization_header_is_401(probe_client):
    resp = await probe_client.get("/probe")
    assert resp.status_code == 401
    assert resp.json() == _EXPECTED_ERROR


@pytest.mark.anyio
async def test_wrong_scheme_basic_is_401(probe_client):
    resp = await probe_client.get("/probe", headers={"Authorization": "Basic dXNlcjpwYXNz"})
    assert resp.status_code == 401
    assert resp.json() == _EXPECTED_ERROR


@pytest.mark.anyio
async def test_wrong_scheme_token_is_401(probe_client):
    resp = await probe_client.get("/probe", headers={"Authorization": f"token {VALID_KEY}"})
    assert resp.status_code == 401
    assert resp.json() == _EXPECTED_ERROR


@pytest.mark.anyio
async def test_correct_scheme_wrong_token_is_401(probe_client):
    resp = await probe_client.get("/probe", headers={"Authorization": "Bearer wrong-token"})
    assert resp.status_code == 401
    assert resp.json() == _EXPECTED_ERROR


@pytest.mark.anyio
async def test_bearer_empty_token_is_401(probe_client):
    resp = await probe_client.get("/probe", headers={"Authorization": "Bearer "})
    assert resp.status_code == 401
    assert resp.json() == _EXPECTED_ERROR


@pytest.mark.anyio
async def test_fail_closed_when_api_key_unset(probe_client_no_key):
    """Even a structurally valid Bearer token must be rejected when API_KEY is unset."""
    resp = await probe_client_no_key.get(
        "/probe", headers={"Authorization": f"Bearer {VALID_KEY}"}
    )
    assert resp.status_code == 401
    assert resp.json() == _EXPECTED_ERROR


@pytest.mark.anyio
async def test_fail_closed_when_api_key_empty(monkeypatch):
    monkeypatch.setenv("API_KEY", "")
    async with AsyncClient(transport=ASGITransport(app=probe_app), base_url="http://test") as c:
        resp = await c.get("/probe", headers={"Authorization": f"Bearer {VALID_KEY}"})
    assert resp.status_code == 401
    assert resp.json() == _EXPECTED_ERROR


# ---------------------------------------------------------------------------
# Regression — healthz must remain public (no auth required)
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_healthz_still_public_no_header(healthz_client, monkeypatch):
    monkeypatch.delenv("API_KEY", raising=False)
    resp = await healthz_client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
