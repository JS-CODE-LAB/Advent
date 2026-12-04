"""Sensors for the Advent integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .calc import Countdown, iso
from .coordinator import AdventConfigEntry, AdventCoordinator, AdventData
from .entity import AdventEntity
from .texts import format_countdown, message


def _cd_attrs(cd: Countdown | None) -> dict[str, Any]:
    if cd is None:
        return {}
    return {
        "months": cd.months,
        "days": cd.days,
        "hours": cd.hours,
        "minutes": cd.minutes,
        "total_minutes": cd.total_minutes,
        "target": iso(cd.target),
    }


def _cd_value(cd: Countdown | None, lang: str, fallback: str) -> str:
    return format_countdown(cd, lang) if cd else message(fallback, lang)


@dataclass(frozen=True, kw_only=True)
class AdventSensorDescription(SensorEntityDescription):
    """Sensor description with value/attribute functions."""

    value_fn: Callable[[AdventData, str], str | int | date | datetime | None]
    attrs_fn: Callable[[AdventData], dict[str, Any]] | None = None


SENSORS = (
    AdventSensorDescription(
        key="dusk",
        translation_key="dusk",
        device_class=SensorDeviceClass.TIMESTAMP,
        icon="mdi:weather-sunset-down",
        value_fn=lambda d, _l: d.dusk_today,
        attrs_fn=lambda d: {"event": d.evening_event},
    ),
    AdventSensorDescription(
        key="dawn",
        translation_key="dawn",
        device_class=SensorDeviceClass.TIMESTAMP,
        icon="mdi:weather-sunset-up",
        value_fn=lambda d, _l: d.dawn_today,
        attrs_fn=lambda d: {"event": d.morning_event},
    ),
    AdventSensorDescription(
        key="candles",
        translation_key="candles",
        icon="mdi:candle",
        value_fn=lambda d, _l: d.candles,
        attrs_fn=lambda d: {"next_candle": iso(d.next_candle)},
    ),
    AdventSensorDescription(
        key="next_candle",
        translation_key="next_candle",
        icon="mdi:timer-sand",
        value_fn=lambda d, l: _cd_value(d.to_candle, l, "all_lit"),
        attrs_fn=lambda d: _cd_attrs(d.to_candle),
    ),
    AdventSensorDescription(
        key="time_to_start",
        translation_key="time_to_start",
        icon="mdi:calendar-start",
        value_fn=lambda d, l: _cd_value(d.to_start, l, "in_progress"),
        attrs_fn=lambda d: _cd_attrs(d.to_start),
    ),
    AdventSensorDescription(
        key="time_to_end",
        translation_key="time_to_end",
        icon="mdi:calendar-end",
        value_fn=lambda d, l: format_countdown(d.to_end, l),
        attrs_fn=lambda d: _cd_attrs(d.to_end),
    ),
    AdventSensorDescription(
        key="start_date",
        translation_key="start_date",
        device_class=SensorDeviceClass.DATE,
        icon="mdi:calendar-start",
        value_fn=lambda d, _l: d.start_date,
    ),
    AdventSensorDescription(
        key="end_date",
        translation_key="end_date",
        device_class=SensorDeviceClass.DATE,
        icon="mdi:calendar-end",
        value_fn=lambda d, _l: d.end_date,
    ),
    AdventSensorDescription(
        key="extension",
        translation_key="extension",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.DAYS,
        icon="mdi:calendar-plus",
        value_fn=lambda d, _l: d.extension_days,
        attrs_fn=lambda d: {
            "mode": d.extension_mode,
            "in_extension": d.in_extension,
            "end_date": d.end_date.isoformat(),
        },
    ),
    AdventSensorDescription(
        key="light_on",
        translation_key="light_on",
        device_class=SensorDeviceClass.TIMESTAMP,
        icon="mdi:lightbulb-on-outline",
        value_fn=lambda d, _l: d.next_on,
    ),
    AdventSensorDescription(
        key="light_off",
        translation_key="light_off",
        device_class=SensorDeviceClass.TIMESTAMP,
        icon="mdi:lightbulb-off-outline",
        value_fn=lambda d, _l: d.next_off,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AdventConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(AdventSensor(coordinator, d) for d in SENSORS)


class AdventSensor(AdventEntity, SensorEntity):
    """Advent sensor."""

    entity_description: AdventSensorDescription

    def __init__(
        self, coordinator: AdventCoordinator, description: AdventSensorDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self):
        return self.entity_description.value_fn(
            self.coordinator.data, self.coordinator.hass.config.language
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        fn = self.entity_description.attrs_fn
        return fn(self.coordinator.data) if fn else None
