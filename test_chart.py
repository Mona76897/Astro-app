from datetime import datetime
from chart import to_julian_day, planet_position
import swisseph as swe

def test_julian_day_j2000():
    # 1 Jan 2000, 12:00 UTC is Julian Day 2451545.0
    assert to_julian_day(datetime(2000, 1, 1, 12, 0), "UTC") == 2451545.0

def test_sun_at_j2000():
    # Sun was at about 10 degrees Capricorn on this moment
    pos = planet_position(2451545.0, swe.SUN)
    assert pos["sign"] == "Capricorn"
    assert 10.0 < pos["degree"] < 11.0