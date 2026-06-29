"""Fixed-key bearer validation — stdlib only (os, hmac). No FastAPI imports."""

import hmac
import os


def get_expected_key() -> str | None:
    """Return the expected API key from the environment, or None if unset/empty."""
    key = os.environ.get("API_KEY", "")
    return key if key else None


def extract_bearer_token(header_value: str | None) -> str | None:
    """Parse 'Authorization: Bearer <token>' and return the token, or None.

    Returns None for: missing header, wrong scheme, empty token after 'Bearer '.
    """
    if not header_value:
        return None
    parts = header_value.split(" ", 1)
    if len(parts) != 2 or parts[0] != "Bearer":
        return None
    token = parts[1]
    return token if token else None


def verify_token(provided: str, expected: str) -> bool:
    """Constant-time compare of two strings using hmac.compare_digest."""
    return hmac.compare_digest(provided.encode(), expected.encode())
