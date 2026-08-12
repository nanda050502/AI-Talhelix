"""Run the Assessment Authoring AI API with: python -m src.main."""

from __future__ import annotations

import uvicorn

from src.config import get_settings


def main() -> None:
    settings = get_settings()
    uvicorn.run("src.api.app:app", host="0.0.0.0", port=8000, reload=settings.debug)


if __name__ == "__main__":
    main()
