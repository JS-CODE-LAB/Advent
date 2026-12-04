"""Isolated calculation tests; no running HA instance required.

Only HA's date utility functions are replaced with a minimal local adapter.
These tests do not validate the HA runtime, config flow, or entity registration.
"""
from datetime import date, datetime, time, timedelta, timezone
import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfo

TZ = ZoneInfo('Europe/Prague')
ROOT = Path(__file__).resolve().parents[1] / 'custom_components' / 'advent'

def local(y, m, d, h=0, minute=0):
    return datetime(y, m, d, h, minute, tzinfo=TZ)

ha = types.ModuleType('homeassistant')
util = types.ModuleType('homeassistant.util')
dt = types.ModuleType('homeassistant.util.dt')
dt.as_local = lambda value: value.astimezone(TZ)
dt.start_of_local_day = lambda value: datetime.combine(value, time.min, TZ)
util.dt = dt
ha.util = util
with patch.dict(sys.modules, {'homeassistant': ha, 'homeassistant.util': util, 'homeassistant.util.dt': dt}):
    spec = importlib.util.spec_from_file_location('advent_test_calc', ROOT / 'calc.py')
    calc = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = calc
    spec.loader.exec_module(calc)

class AdventTests(unittest.TestCase):
    def test_calendar_many_years(self):
        for year in range(1900, 2101):
            first = calc.first_advent(year)
            fourth = calc.fourth_advent(year)
            self.assertEqual(first.weekday(), 6)
            self.assertEqual((fourth-first).days, 21)
            self.assertLessEqual(date(year,11,27), first)
            self.assertLessEqual(first, date(year,12,3))
            self.assertLessEqual((date(year,12,24)-fourth).days, 6)

    def test_2026(self):
        self.assertEqual(calc.first_advent(2026), date(2026,11,29))
        self.assertEqual(calc.fourth_advent(2026), date(2026,12,20))

    def test_christmas_eve_sunday(self):
        self.assertEqual(calc.first_advent(2023), date(2023,12,3))
        self.assertEqual(calc.fourth_advent(2023), date(2023,12,24))

    def test_candles_boundaries(self):
        self.assertEqual(calc.candles_lit(local(2026,11,28,23,59)), 0)
        for i, d in enumerate([local(2026,11,29), local(2026,12,6),local(2026,12,13),local(2026,12,20)],1):
            self.assertEqual(calc.candles_lit(d), i)
        self.assertEqual(calc.candles_lit(local(2026,12,25)), 0)

    def test_three_kings(self):
        self.assertEqual(calc.last_day(2026,13),date(2027,1,6))
        self.assertEqual(calc.candles_lit(local(2027,1,6,23,59),13),4)
        self.assertEqual(calc.candles_lit(local(2027,1,7),13),0)

    def test_custom_extension(self):
        self.assertEqual(calc.last_day(2026,60),date(2027,2,22))
        self.assertEqual(calc.candles_lit(local(2027,2,22,23,59),60),4)
        self.assertEqual(calc.candles_lit(local(2027,2,23),60),0)

    def test_next_candle(self):
        self.assertEqual(calc.next_candle_time(local(2026,12,4)),local(2026,12,6))
        self.assertIsNone(calc.next_candle_time(local(2026,12,20)))
        self.assertEqual(calc.next_candle_time(local(2026,12,25)),local(2027,11,28))

    def test_period_end_exclusive(self):
        self.assertEqual(calc.period_bounds(2026)[1],local(2026,12,25))
        self.assertEqual(calc.current_or_next_period(local(2026,12,25))[0],local(2027,11,28))

    def test_countdown_dst(self):
        spring = calc.countdown(local(2026,3,28,12),local(2026,3,29,12))
        self.assertEqual((spring.days,spring.total_minutes),(1,23*60))
        autumn = calc.countdown(local(2026,10,24,12),local(2026,10,25,12))
        self.assertEqual((autumn.days,autumn.total_minutes),(1,25*60))

    def test_countdown_past(self):
        cd = calc.countdown(local(2026,12,4),local(2026,12,3))
        self.assertEqual((cd.months,cd.days,cd.hours,cd.minutes,cd.total_minutes),(0,0,0,0,0))

    def test_merge_windows(self):
        a = local(2026,12,4,16); b = a + timedelta(hours=12)
        self.assertEqual(calc.merge_windows([(a,b),(b-timedelta(hours=1), b+timedelta(hours=1))]),[(a,b+timedelta(hours=1))])
        self.assertEqual(calc.merge_windows([(a,b),(b,b+timedelta(hours=1))]),[(a,b+timedelta(hours=1))])
        self.assertEqual(calc.merge_windows([(a,b),(b+timedelta(hours=1),b+timedelta(hours=2))]),[(a,b),(b+timedelta(hours=1),b+timedelta(hours=2))])

if __name__ == '__main__':
    unittest.main()
