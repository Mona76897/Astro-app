import swisseph as swe
from datetime import datetime
from zoneinfo import ZoneInfo
swe.set_sid_mode(swe.SIDM_LAHIRI)

SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo",
         "Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]

def to_julian_day(local_dt: datetime, tz_name: str) -> float:
    """Local birth time + timezone name -> Julian Day (UT)."""
    aware = local_dt.replace(tzinfo=ZoneInfo(tz_name))   # 1. attach the timezone
    utc = aware.astimezone(ZoneInfo("UTC"))              # 2. convert to UTC
    hour = utc.hour + utc.minute / 60                    # 3. decimal hour
    return swe.julday(utc.year, utc.month, utc.day, hour)

    # TODO 1: attach tz_name to local_dt, convert to UTC,
    # then call swe.julday(year, month, day, hour_as_decimal)

def longitude_to_sign(lon: float) -> tuple[str, float]:
    lon = lon % 360              # keep the value inside 0 to 360
    index = int(lon // 30)       # which 30° block (0 = Aries ... 11 = Pisces)
    degree = lon % 30            # how far into that block
    return SIGNS[index], degree

print(longitude_to_sign(256.4))   # expect ('Sagittarius', 16.4)
print(longitude_to_sign(0))       # expect ('Aries', 0.0)
print(longitude_to_sign(359.9))   # expect ('Pisces', 29.9)
print(longitude_to_sign(30))      # expect ('Taurus', 0.0)
print(longitude_to_sign(-5))      # expect ('Pisces', 25.0)

def planet_position(jd: float, planet_id: int) -> dict:
    """Return sign, degree and retrograde flag for one planet."""
    flags = swe.FLG_MOSEPH | swe.FLG_SPEED | swe.FLG_SIDEREAL
    result, _ = swe.calc_ut(jd, planet_id, flags)
    lon = result[0]          # sidereal longitude, 0 to 360
    speed = result[3]        # degrees per day; negative means retrograde
    sign, degree = longitude_to_sign(lon)
    return {
        "sign": sign,
        "degree": degree,
        "longitude": lon,
        "retrograde": speed < 0,
    }
    # TODO 3: use swe.calc_ut(jd, planet_id, swe.FLG_SWIEPH | swe.FLG_SPEED)
    # result[0][0] is longitude, result[0][3] is speed (negative = retrograde)