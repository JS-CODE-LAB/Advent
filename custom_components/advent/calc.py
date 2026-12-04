"""Pure calculation helpers for the Advent integration."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta

from dateutil.relativedelta import relativedelta

from homeassistant.util import dt as dt_util


def fourth_advent(year: int) -> date:
    """Return the date of the 4th Advent Sunday (Sunday on or before Dec 24)."""
    christmas_eve = date(year, 12, 24)
    return christmas_eve - timedelta(days=(christmas_eve.weekday() + 1) % 7)


def first_advent(year: int) -> date:
    """Return the date of the 1st Advent Sunday."""
    return fourth_advent(year) - timedelta(days=21)


def last_day(year: int, extra: int = 0) -> date:
    """Last (inclusive) day of Advent, optionally extended by `extra` days."""
    return date(year, 12, 24) + timedelta(days=extra)


def advent_dates(year: int, extra: int = 0) -> list[date]:
    """Return all calendar days of Advent (1st Advent Sunday .. last day)."""
    first = first_advent(year)
    last = last_day(year, extra)
    return [first + timedelta(days=i) for i in range((last - first).days + 1)]


def period_bounds(year: int, extra: int = 0) -> tuple[datetime, datetime]:
    """Return (start, end) of Advent as local datetimes. End is exclusive."""
    return (
        dt_util.start_of_local_day(first_advent(year)),
        dt_util.start_of_local_day(last_day(year, extra) + timedelta(days=1)),
    )


def current_or_next_period(now: datetime, extra: int = 0) -> tuple[datetime, datetime]:
    """Return the running Advent (incl. extension), or the upcoming one."""
    for year in (now.year - 1, now.year):
        start, end = period_bounds(year, extra)
        if now < end:
            return start, end
    return period_bounds(now.year + 1, extra)


def candles_lit(now: datetime, extra: int = 0) -> int:
    """Number of candles that should burn right now (0-4)."""
    start, end = current_or_next_period(now, extra)
    if not start <= now < end:
        return 0
    week = (now.date() - start.date()).days // 7 + 1
    return min(week, 4)


def next_candle_time(now: datetime, extra: int = 0) -> datetime | None:
    """Moment when the next candle is lit, None if all 4 already burn."""
    start, _end = current_or_next_period(now, extra)
    if now < start:
        return start
    lit = candles_lit(now, extra)
    if lit >= 4:
        return None
    return dt_util.start_of_local_day(start.date() + timedelta(days=7 * lit))


@dataclass(frozen=True)
class Countdown:
    """Time remaining split into calendar units."""

    months: int
    days: int
    hours: int
    minutes: int
    total_minutes: int
    target: datetime


def countdown(now: datetime, target: datetime) -> Countdown:
    """Split the time from now to target into months/days/hours/minutes."""
    seconds = max((target.timestamp() - now.timestamp()), 0)
    start = dt_util.as_local(now).replace(tzinfo=None)
    finish = dt_util.as_local(target).replace(tzinfo=None)
    rd = relativedelta(max(start, finish), start) if seconds else relativedelta(start, start)
    return Countdown(
        months=rd.years * 12 + rd.months,
        days=rd.days,
        hours=rd.hours,
        minutes=rd.minutes,
        total_minutes=int(seconds // 60),
        target=target,
    )


def iso(value: datetime | None) -> str | None:
    """Local ISO string or None."""
    return dt_util.as_local(value).isoformat() if value else None


def merge_windows(windows: list[tuple[datetime, datetime]]) -> list[tuple[datetime, datetime]]:
    """Merge intersecting or adjacent lighting intervals."""
    merged: list[tuple[datetime, datetime]] = []
    for on, off in sorted(windows):
        if merged and on <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(off, merged[-1][1]))
        else:
            merged.append((on, off))
    return merged
