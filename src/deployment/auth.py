"""Custom authentication handler for production deployments.

This module provides an example authentication handler that can
be referenced in the langgraph.json config under the "auth" field.

Usage in langgraph.json:
    "auth": {"path": "./src/deployment/auth.py:auth_handler"}
"""

import os
import logging

logger = logging.getLogger(__name__)


def auth_handler(request_headers: dict) -> dict:
    """Validate incoming request authentication.

    This is a minimal example. Replace with your actual auth logic
    (JWT validation, API key lookup, OAuth token introspection, etc.).

    Args:
        request_headers: Dictionary of HTTP request headers.

    Returns:
        Dict with user identity information if authenticated.

    Raises:
        ValueError: If authentication fails.
    """
    api_key = request_headers.get("x-api-key", "")
    expected_key = os.environ.get("APP_API_KEY", "")

    if not expected_key:
        logger.warning("APP_API_KEY not set; auth is disabled")
        return {"user": "anonymous"}

    if api_key != expected_key:
        raise ValueError("Invalid API key")

    return {"user": "authenticated-user", "api_key": api_key[:8] + "..."}
