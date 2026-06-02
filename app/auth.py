"""API Key authentication middleware."""
import os

from fastapi import HTTPException, Request, Security
from fastapi.security import APIKeyHeader

API_KEY = os.getenv("API_KEY", "")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def require_api_key(
    request: Request,
    api_key: str | None = Security(api_key_header),
):
    """Validate API key. If API_KEY env var is empty, allow all (dev mode)."""
    if not API_KEY:
        return True  # dev mode

    if api_key == API_KEY:
        return True

    raise HTTPException(status_code=401, detail="Invalid or missing API key")
