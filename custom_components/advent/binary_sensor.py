"""Binary sensors: Advent period and Advent lighting."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .calc import iso
from .coordinator import AdventConfigEntry, AdventCoordinator, AdventData
from .entity import AdventEntity


@dataclass(frozen=True, kw_only=True)
class AdventBinaryDescription(BinarySensorEntityDescription):
    """Binary sensor description."""

    is_on_fn: Callable[[AdventData], bool]
    attrs_fn: Callable[[AdventData], dict[str, Any]]


BINARY_SENSORS = (
    AdventBinaryDescription(
        key="advent_active",
        translation_key="advent_active",
        icon="mdi:candle",
        is_on_fn=lambda d: d.is_advent,
        attrs_fn=lambda d: {
            "start": iso(d.period_start),
            "end": iso(d.period_end),
            "start_date": d.start_date.isoformat(),
            "end_date": d.end_date.isoformat(),
            "candles": d.candles,
            "extension_days": d.extension_days,
            "in_extension": d.in_extension,
        },
    ),
    AdventBinaryDescription(
        key="lighting",
        translation_key="lighting",
        icon="mdi:string-lights",
        is_on_fn=lambda d: d.lighting_on,
        attrs_fn=lambda d: {
            "window_on": iso(d.window_on),
            "window_off": iso(d.window_off),
            "next_on": iso(d.next_on),
            "next_off": iso(d.next_off),
            "evening_event": d.evening_event,
            "morning_event": d.morning_event,
            "on_offset_min": d.on_offset,
            "off_offset_min": d.off_offset,
            "extension_days": d.extension_days,
        },
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AdventConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(AdventBinarySensor(coordinator, d) for d in BINARY_SENSORS)


class AdventBinarySensor(AdventEntity, BinarySensorEntity):
    """Advent binary sensor."""

    entity_description: AdventBinaryDescription

    def __init__(
        self, coordinator: AdventCoordinator, description: AdventBinaryDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool:
        return self.entity_description.is_on_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return self.entity_description.attrs_fn(self.coordinator.data)
