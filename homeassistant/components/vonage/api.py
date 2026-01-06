"""API client for Vonage."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

from aiohttp import ClientError

from homeassistant.helpers.aiohttp_client import async_get_clientsession


@dataclass(slots=True)
class VonageAccountInfo:
    """Account info returned from Vonage."""

    value: float
    auto_reload: bool


class VonageAuthError(Exception):
    """Raised when authentication fails."""


class VonageConnectionError(Exception):
    """Raised when the API cannot be reached."""


async def async_get_account_info(
    hass, api_key: str, api_secret: str
) -> VonageAccountInfo:
    """Fetch account info (balance) to validate credentials."""
    session = async_get_clientsession(hass)
    url = "https://rest.nexmo.com/account/get-balance"
    params = {"api_key": api_key, "api_secret": api_secret}

    try:
        async with asyncio.timeout(10):
            async with session.get(url, params=params) as resp:
                data = await resp.json(content_type=None)
    except (TimeoutError, ClientError) as err:
        raise VonageConnectionError from err

    # Vonage returns a JSON body with 'error-code' on auth failure.
    if isinstance(data, dict) and str(data.get("error-code", "0")) != "0":
        raise VonageAuthError(data.get("error-code-label", "invalid_auth"))

    try:
        value = float(data["value"])
        auto_reload = bool(data.get("autoReload"))
    except (KeyError, TypeError, ValueError) as err:
        # Unexpected response; treat as connection error so the user can retry.
        raise VonageConnectionError from err

    return VonageAccountInfo(value=value, auto_reload=auto_reload)
