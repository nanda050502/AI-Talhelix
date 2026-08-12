"""API envelope helpers following API_SPECIFICATION.md.

Standard success/error response shapes with requestId and timestamp.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi.responses import JSONResponse


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def success(
    data: Any, metadata: dict[str, Any] | None = None, request_id: str = ""
) -> dict[str, Any]:
    """Build the standard success envelope."""
    return {
        "success": True,
        "data": data,
        "metadata": metadata or {},
        "requestId": request_id,
        "timestamp": now_iso(),
    }


def error(
    code: str,
    message: str,
    details: list[str] | None = None,
    request_id: str = "",
    status_code: int = 400,
) -> JSONResponse:
    """Build and return a standard error envelope response."""
    payload = {
        "success": False,
        "error": {"code": code, "message": message, "details": details or []},
        "requestId": request_id,
        "timestamp": now_iso(),
    }
    return JSONResponse(status_code=status_code, content=payload)
