"""Config flow for the Silonn SLIM41 Ice Maker integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult

from .api import SilonnSlim41Client, SilonnSlim41Error
from .const import (
    CONF_DEVICE_ID,
    CONF_HOST,
    CONF_LOCAL_KEY,
    CONF_NAME,
    CONF_PROTOCOL_VERSION,
    DEFAULT_NAME,
    DEFAULT_PROTOCOL_VERSION,
    DOMAIN,
    SUPPORTED_PROTOCOL_VERSIONS,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
        vol.Required(CONF_HOST): str,
        vol.Required(CONF_DEVICE_ID): str,
        vol.Required(CONF_LOCAL_KEY): str,
        vol.Required(
            CONF_PROTOCOL_VERSION, default=DEFAULT_PROTOCOL_VERSION
        ): vol.In(SUPPORTED_PROTOCOL_VERSIONS),
    }
)


class SilonnSlim41ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Silonn SLIM41 Ice Maker."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            device_id = user_input[CONF_DEVICE_ID].strip()
            host = user_input[CONF_HOST].strip()
            local_key = user_input[CONF_LOCAL_KEY].strip()
            protocol_version = user_input[CONF_PROTOCOL_VERSION]
            name = user_input[CONF_NAME].strip() or DEFAULT_NAME

            await self.async_set_unique_id(device_id)
            self._abort_if_unique_id_configured()

            client = SilonnSlim41Client(
                device_id=device_id,
                host=host,
                local_key=local_key,
                protocol_version=protocol_version,
            )

            try:
                await self.hass.async_add_executor_job(client.fetch_state)
            except SilonnSlim41Error as err:
                _LOGGER.warning("Connection test failed for %s: %s", host, err)
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected error connecting to Silonn SLIM41")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title=name,
                    data={
                        CONF_NAME: name,
                        CONF_HOST: host,
                        CONF_DEVICE_ID: device_id,
                        CONF_LOCAL_KEY: local_key,
                        CONF_PROTOCOL_VERSION: protocol_version,
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )
