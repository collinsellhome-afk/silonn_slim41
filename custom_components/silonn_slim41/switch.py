"""Switch entities for the Silonn SLIM41 Ice Maker."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_DEVICE_ID,
    CONF_NAME,
    DEFAULT_NAME,
    DOMAIN,
    DP_MAKE_ICE,
    DP_POWER,
    DP_SELF_CLEAN,
)
from .coordinator import SilonnSlim41Coordinator


@dataclass(frozen=True, kw_only=True)
class SilonnSwitchDescription(SwitchEntityDescription):
    """Describe a Silonn SLIM41 switch entity."""

    dp_id: int
    data_key: str
    requires_power: bool = False


SWITCH_DESCRIPTIONS: tuple[SilonnSwitchDescription, ...] = (
    SilonnSwitchDescription(
        key="power",
        name="Power",
        icon="mdi:power",
        dp_id=DP_POWER,
        data_key="power",
    ),
    SilonnSwitchDescription(
        key="make_ice",
        name="Make Ice",
        icon="mdi:snowflake",
        dp_id=DP_MAKE_ICE,
        data_key="make_ice",
        requires_power=True,
    ),
    SilonnSwitchDescription(
        key="self_clean",
        name="Self-Clean",
        icon="mdi:water-sync",
        dp_id=DP_SELF_CLEAN,
        data_key="self_clean",
        requires_power=True,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Silonn SLIM41 switches from a config entry."""
    coordinator: SilonnSlim41Coordinator = hass.data[DOMAIN][entry.entry_id]
    device_id = entry.data[CONF_DEVICE_ID]
    device_name = entry.data.get(CONF_NAME, DEFAULT_NAME)

    async_add_entities(
        SilonnSlim41Switch(coordinator, device_id, device_name, description)
        for description in SWITCH_DESCRIPTIONS
    )


class SilonnSlim41Switch(CoordinatorEntity[SilonnSlim41Coordinator], SwitchEntity):
    """Representation of a Silonn SLIM41 switch."""

    entity_description: SilonnSwitchDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: SilonnSlim41Coordinator,
        device_id: str,
        device_name: str,
        description: SilonnSwitchDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{device_id}_{description.key}"

        info = (coordinator.data or {}).get("device_info") or {}
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=device_name,
            manufacturer="Silonn",
            model="SLIM41",
            serial_number=info.get("sn"),
        )

    @property
    def is_on(self) -> bool | None:
        """Return True if the switch is currently on."""
        if not self.coordinator.data:
            return None
        return bool(self.coordinator.data.get(self.entity_description.data_key, False))

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on (powering on first if needed for Make Ice / Clean)."""
        if self.entity_description.requires_power and not (
            self.coordinator.data and self.coordinator.data.get("power")
        ):
            await self.coordinator.async_set_dp_type(DP_POWER, True)
        await self.coordinator.async_set_dp_type(self.entity_description.dp_id, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        await self.coordinator.async_set_dp_type(self.entity_description.dp_id, False)
