from __future__ import annotations

from typing import Any

from django.http import HttpRequest


def app_settings(request: HttpRequest) -> dict[str, Any]:
    """
    Inject small global settings into all templates.

    Currently used for:
    - app name
    - dark mode flag (from session)
    """

    return {
        "APP_NAME": "SmartSpend",
        "dark_mode": request.session.get("dark_mode", False),
    }


