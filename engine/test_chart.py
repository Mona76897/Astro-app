from datetime import datetime
from chart import to_julian_day, planet_position
import swisseph as swe

def test_julian_day_j2000():
    # 1 Jan 2000, 12:00 UTC is Julian Day 2451545.0
    assert to_julian_day(datetime(2000, 1, 1, 12, 0), "UTC") == 2451545.0

def test_sun_at_j2000():
    # Sidereal (Lahiri): Sun was about 16.5 degrees Sagittarius
    pos = planet_position(2451545.0, swe.SUN)
    assert pos["sign"] == "Sagittarius"
    assert 16.0 < pos["degree"] < 17.0


from chart import to_julian_day, all_planets

def test_priya_chart():
    jd = to_julian_day(datetime(1995, 8, 15, 6, 30), "Asia/Kolkata")
    chart = all_planets(jd)
    assert chart["Moon"]["sign"] == "Pisces"
    assert chart["Moon"]["nakshatra"] == "Revati"
    assert chart["Saturn"]["retrograde"] is True
    assert chart["Rahu"]["sign"] == "Libra"
    assert chart["Ketu"]["sign"] == "Aries"