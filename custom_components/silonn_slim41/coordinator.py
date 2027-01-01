"""DataUpdateCoordinator for the Silonn SLIM41 Ice Maker."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import SilonnSlim41Client, SilonnSlim41Error
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class SilonnSlim41Coordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Manage local polling and command dispatch for the Silonn SLIM41."""

    def __init__(self, hass: HomeAssistant, client: SilonnSlim41Client, name: str) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{name}",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.client = client

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch latest state from the ice maker over local Wi-Fi."""
        try:
            return await self.hass.async_add_executor_job(self.client.fetch_state)
        except SilonnSlim41Error as err:
            raise UpdateFailed(f"Error communicating with Silonn SLIM41: {err}") from err
        except Exception as err:
            raise UpdateFailed(f"Unexpected error polling Silonn SLIM41: {err}") from err

    async def async_set_dp_type(self, dp_id: int, value: bool) -> None:
        """Send a DP toggle command and refresh state."""
        try:
            await self.hass.async_add_executor_job(
                self.client.set_dp_type, dp_id, int(value)
            )
        except SilonnSlim41Error as err:
            raise UpdateFailed(f"Error sending command to DP {dp_id}: {err}") from err
        await self.async_request_refresh()
