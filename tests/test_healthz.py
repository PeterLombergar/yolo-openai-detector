import pytest
from httpx import ASGITransport, AsyncClient

from cpu_yolo_openai.api.app import app


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


@pytest.mark.anyio
async def test_healthz_returns_200(client):
    response = await client.get("/healthz")
    assert response.status_code == 200


@pytest.mark.anyio
async def test_healthz_returns_expected_body(client):
    response = await client.get("/healthz")
    assert response.json() == {"status": "ok"}
