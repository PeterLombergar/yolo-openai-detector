"""FastAPI dependencies and shared exception handlers.

auth/ stays stdlib-only; FastAPI/HTTPException live here.
"""

from fastapi import Header, HTTPException, Request
from fastapi.responses import JSONResponse

from cpu_yolo_openai.auth import extract_bearer_token, get_expected_key, verify_token

_401_BODY = {
    "error": {
        "message": "Invalid API key.",
        "type": "invalid_request_error",
        "code": "invalid_api_key",
        "param": None,
    }
}


async def openai_http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Return HTTPException.detail directly as the JSON body when it is a dict.

    This produces the OpenAI error envelope shape {"error": {...}} instead of
    FastAPI's default {"detail": ...} wrapping.
    """
    if isinstance(exc.detail, dict):
        return JSONResponse(status_code=exc.status_code, content=exc.detail)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


def require_auth(authorization: str | None = Header(default=None)) -> None:
    """FastAPI dependency: reject any request without a valid bearer key.

    Fail-closed: if API_KEY is unset or empty in the environment, every request
    is rejected regardless of what token the client sends.
    """
    expected = get_expected_key()
    if expected is None:
        raise HTTPException(status_code=401, detail=_401_BODY)

    token = extract_bearer_token(authorization)
    if token is None:
        raise HTTPException(status_code=401, detail=_401_BODY)

    if not verify_token(token, expected):
        raise HTTPException(status_code=401, detail=_401_BODY)
