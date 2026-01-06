"""Config flow for Vonage."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_API_KEY
from homeassistant.helpers import config_validation as cv

from .api import VonageAuthError, VonageConnectionError, async_get_account_info
from .const import CONF_API_SECRET, DOMAIN


class VonageConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Vonage."""

    VERSION = 1
    MINOR_VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, str] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            errors: dict[str, str] = {}

            try:
                await async_get_account_info(
                    self.hass,
                    user_input[CONF_API_KEY],
                    user_input[CONF_API_SECRET],
                )
            except VonageAuthError:
                errors["base"] = "invalid_auth"
            except VonageConnectionError:
                errors["base"] = "cannot_connect"

            if not errors:
                return self.async_create_entry(title="Vonage", data=user_input)

        schema = vol.Schema(
            {
                vol.Required(CONF_API_KEY): cv.string,
                vol.Required(CONF_API_SECRET): cv.string,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors if user_input is not None else None,
        )
