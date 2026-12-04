"""Coordinator computing all Advent values."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from functools import lru_cache
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.sun import get_astral_event_date
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .calc import (
    Countdown,
    advent_dates,
    candles_lit,
    countdown,
    current_or_next_period,
    first_advent,
    merge_windows,
    next_candle_time,
)
from .const import (
    CONF_EVENING_EVENT,
    CONF_EXTENSION_DAYS,
    CONF_EXTENSION_MODE,
    CONF_MORNING_EVENT,
    CONF_OFF_OFFSET,
    CONF_ON_OFFSET,
    DEFAULT_EVENING_EVENT,
    DEFAULT_EXTENSION_DAYS,
    DEFAULT_EXTENSION_MODE,
    DEFAULT_MORNING_EVENT,
    DEFAULT_OFFSET,
    DOMAIN,
    EXT_CUSTOM,
    EXT_THREE_KINGS,
    MAX_EXTENSION,
    THREE_KINGS_DAYS,
)

_LOGGER = logging.getLogger(__name__)

type AdventConfigEntry = ConfigEntry[AdventCoordinator]


@dataclass
class AdventData:
    """Snapshot of all computed values."""

    now: datetime
    period_start: datetime
    period_end: datetime
    start_date: date
    end_date: date
    is_advent: bool
    candles: int
    next_candle: datetime | None
    to_start: Countdown | None
    to_end: Countdown
    to_candle: Countdown | None
    dusk_today: datetime | None
    dawn_today: datetime | None
    lighting_on: bool
    window_on: datetime | None
    window_off: datetime | None
    next_on: datetime | None
    next_off: datetime | None
    evening_event: str
    morning_event: str
    on_offset: int
    off_offset: int
    extension_mode: str
    extension_days: int
    in_extension: bool


class AdventCoordinator(DataUpdateCoordinator[AdventData]):
    """Compute Advent state; refreshed every minute and on sun transitions."""

    config_entry: AdventConfigEntry

    def __init__(self, hass: HomeAssistant, entry: AdventConfigEntry) -> None:
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=None
        )
        self._cancel_transition = None

    # ------------------------------------------------------------------
    @property
    def settings(self) -> dict:
        """Merged data + options."""
        return {**self.config_entry.data, **self.config_entry.options}

    def _event(self, event: str, day: date) -> datetime | None:
        config = self.hass.config
        return self._cached_event(
            event, day, config.latitude, config.longitude, config.elevation,
            config.time_zone,
        )

    @lru_cache(maxsize=1024)
    def _cached_event(
        self, event: str, day: date, latitude: float, longitude: float,
        elevation: float, time_zone: str,
    ) -> datetime | None:
        try:
            return get_astral_event_date(self.hass, event, day)
        except (ValueError, TypeError):
            return None

    async def async_tick(self, _now: datetime) -> None:
        """Called every full minute."""
        await self.async_refresh()

    async def async_shutdown(self) -> None:
        """Cancel scheduled callbacks."""
        self._clear_transition()
        self._cached_event.cache_clear()
        await super().async_shutdown()

    def _clear_transition(self) -> None:
        if self._cancel_transition:
            self._cancel_transition()
            self._cancel_transition = None

    @callback
    def _handle_transition(self, _now: datetime) -> None:
        self._cancel_transition = None
        self.hass.async_create_task(self.async_refresh())

    # ------------------------------------------------------------------
    async def _async_update_data(self) -> AdventData:
        s = self.settings
        evening = s.get(CONF_EVENING_EVENT, DEFAULT_EVENING_EVENT)
        morning = s.get(CONF_MORNING_EVENT, DEFAULT_MORNING_EVENT)
        on_offset = int(s.get(CONF_ON_OFFSET, DEFAULT_OFFSET))
        off_offset = int(s.get(CONF_OFF_OFFSET, DEFAULT_OFFSET))

        mode = s.get(CONF_EXTENSION_MODE, DEFAULT_EXTENSION_MODE)
        if mode == EXT_THREE_KINGS:
            extra = THREE_KINGS_DAYS
        elif mode == EXT_CUSTOM:
            extra = max(0, min(int(s.get(CONF_EXTENSION_DAYS, DEFAULT_EXTENSION_DAYS)), MAX_EXTENSION))
        else:
            extra = 0

        now = dt_util.now()
        today = now.date()

        start, end = current_or_next_period(now, extra)
        is_advent = start <= now < end
        in_extension = is_advent and now >= dt_util.start_of_local_day(
            date(start.year, 12, 25)
        )
        next_candle = next_candle_time(now, extra)

        # --- lighting windows (evening of day D -> morning of D+1) -------
        nights = sorted(
            d
            for year in (now.year - 1, now.year, now.year + 1)
            for d in advent_dates(year, extra)
            if d >= today - timedelta(days=2)
        )

        windows: list[tuple[datetime, datetime]] = []
        for night in nights:
            dusk = self._event(evening, night)
            dawn = self._event(morning, night + timedelta(days=1))
            if dusk is None or dawn is None:
                continue
            on = dusk + timedelta(minutes=on_offset)
            off = dawn + timedelta(minutes=off_offset)
            if on < off and off > now:
                windows.append((on, off))

        # Consecutive windows can overlap with large offsets at high latitudes.
        merged = merge_windows(windows)

        active = next((w for w in merged if w[0] <= now < w[1]), None)
        future = [w for w in merged if w[0] > now]
        window = active or (future[0] if future else None)
        lighting_on = active is not None
        next_on = future[0][0] if future else None
        next_off = window[1] if window else None

        # --- schedule exact refresh on next lighting change --------------
        self._clear_transition()
        change = [t for t in (next_on, next_off) if t is not None and t > now]
        if change:
            self._cancel_transition = async_track_point_in_utc_time(
                self.hass, self._handle_transition, min(change)
            )

        return AdventData(
            now=now,
            period_start=start,
            period_end=end,
            start_date=first_advent(start.year),
            end_date=(end - timedelta(days=1)).date(),
            is_advent=is_advent,
            candles=candles_lit(now, extra),
            next_candle=next_candle,
            to_start=None if is_advent else countdown(now, start),
            to_end=countdown(now, end),
            to_candle=countdown(now, next_candle) if next_candle else None,
            dusk_today=self._event(evening, today),
            dawn_today=self._event(morning, today),
            lighting_on=lighting_on,
            window_on=window[0] if window else None,
            window_off=window[1] if window else None,
            next_on=next_on,
            next_off=next_off,
            evening_event=evening,
            morning_event=morning,
            on_offset=on_offset,
            off_offset=off_offset,
            extension_mode=mode,
            extension_days=extra,
            in_extension=in_extension,
        )
