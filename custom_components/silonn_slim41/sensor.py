"""Sensor entities for the Silonn SLIM41 Ice Maker."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_DEVICE_ID, CONF_NAME, DEFAULT_NAME, DOMAIN
from .coordinator import SilonnSlim41Coordinator


@dataclass(frozen=True, kw_only=True)
class SilonnSensorDescription(SensorEntityDescription):
    """Describe a Silonn SLIM41 sensor entity."""

    data_key: str


SENSOR_DESCRIPTIONS: tuple[SilonnSensorDescription, ...] = (
    SilonnSensorDescription(
        key="clean_time_remaining",
        name="Clean Time Remaining",
        icon="mdi:timer-outline",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        data_key="clean_time_remaining",
    ),
    SilonnSensorDescription(
        key="error_code",
        name="Error Code",
        icon="mdi:alert-circle-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        data_key="error_code",
    ),
    SilonnSensorDescription(
        key="cycle_type",
        name="Cycle Type",
        icon="mdi:state-machine",
        entity_category=EntityCategory.DIAGNOSTIC,
        data_key="cycle_type",
    ),
    SilonnSensorDescription(
        key="cycle_reason",
        name="Cycle Reason",
        icon="mdi:information-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        data_key="cycle_reason",
    ),
    SilonnSensorDescription(
        key="cycle_time",
        name="Cycle Timer",
        icon="mdi:timer-sand",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        entity_category=EntityCategory.DIAGNOSTIC,
        data_key="cycle_time",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Silonn SLIM41 sensors from a config entry."""
    coordinator: SilonnSlim41Coordinator = hass.data[DOMAIN][entry.entry_id]
    device_id = entry.data[CONF_DEVICE_ID]
    device_name = entry.data.get(CONF_NAME, DEFAULT_NAME)

    async_add_entities(
        SilonnSlim41Sensor(coordinator, device_id, device_name, description)
        for description in SENSOR_DESCRIPTIONS
    )


class SilonnSlim41Sensor(CoordinatorEntity[SilonnSlim41Coordinator], SensorEntity):
    """Representation of a Silonn SLIM41 sensor."""

    entity_description: SilonnSensorDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: SilonnSlim41Coordinator,
        device_id: str,
        device_name: str,
        description: SilonnSensorDescription,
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
    def native_value(self) -> Any:
        """Return the sensor value."""
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get(self.entity_description.data_key)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Attach DP 114 metadata to the error code sensor for easy diagnostics."""
        if self.entity_description.key != "error_code" or not self.coordinator.data:
            return None
        info = self.coordinator.data.get("device_info") or {}
        if not isinstance(info, dict):
            return None
        return {
            "init": self.coordinator.data.get("init"),
            "clean_time_cfg": info.get("clean_time"),
            "anti_freeze_check": info.get("Anti_freeze_check"),
            "anti_freeze_protect": info.get("Anti_freeze_protect"),
            "key_stone": info.get("key_stone"),
        }
