"""Binary sensor entities for the Silonn SLIM41 Ice Maker."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_DEVICE_ID, CONF_NAME, DEFAULT_NAME, DOMAIN
from .coordinator import SilonnSlim41Coordinator


@dataclass(frozen=True, kw_only=True)
class SilonnBinarySensorDescription(BinarySensorEntityDescription):
    """Describe a Silonn SLIM41 binary sensor entity."""

    data_key: str


BINARY_SENSOR_DESCRIPTIONS: tuple[SilonnBinarySensorDescription, ...] = (
    SilonnBinarySensorDescription(
        key="ice_active",
        name="Ice Making Active",
        icon="mdi:cube-outline",
        device_class=BinarySensorDeviceClass.RUNNING,
        data_key="ice_active",
    ),
    SilonnBinarySensorDescription(
        key="clean_active",
        name="Self-Cleaning Active",
        icon="mdi:water-sync",
        device_class=BinarySensorDeviceClass.RUNNING,
        data_key="clean_active",
    ),
    SilonnBinarySensorDescription(
        key="has_error",
        name="Error",
        device_class=BinarySensorDeviceClass.PROBLEM,
        data_key="has_error",
    ),
    # Diagnostic status flags whose exact meaning (e.g. Ice Full, Water Low,
    # Clean Reminder) can be confirmed once triggered on the unit.
    SilonnBinarySensorDescription(
        key="status_104",
        name="Status Flag 104",
        icon="mdi:flag-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        data_key="status_104",
    ),
    SilonnBinarySensorDescription(
        key="status_106",
        name="Status Flag 106",
        icon="mdi:flag-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        data_key="status_106",
    ),
    SilonnBinarySensorDescription(
        key="status_107",
        name="Status Flag 107",
        icon="mdi:flag-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        data_key="status_107",
    ),
    SilonnBinarySensorDescription(
        key="status_108",
        name="Status Flag 108",
        icon="mdi:flag-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        data_key="status_108",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Silonn SLIM41 binary sensors from a config entry."""
    coordinator: SilonnSlim41Coordinator = hass.data[DOMAIN][entry.entry_id]
    device_id = entry.data[CONF_DEVICE_ID]
    device_name = entry.data.get(CONF_NAME, DEFAULT_NAME)

    async_add_entities(
        SilonnSlim41BinarySensor(coordinator, device_id, device_name, description)
        for description in BINARY_SENSOR_DESCRIPTIONS
    )


class SilonnSlim41BinarySensor(
    CoordinatorEntity[SilonnSlim41Coordinator], BinarySensorEntity
):
    """Representation of a Silonn SLIM41 binary sensor."""

    entity_description: SilonnBinarySensorDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: SilonnSlim41Coordinator,
        device_id: str,
        device_name: str,
        description: SilonnBinarySensorDescription,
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
        """Return True if the binary sensor is on."""
        if not self.coordinator.data:
            return None
        return bool(self.coordinator.data.get(self.entity_description.data_key, False))
