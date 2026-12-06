import swisseph as swe
from datetime import datetime
from zoneinfo import ZoneInfo
swe.set_sid_mode(swe.SIDM_LAHIRI)

SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo",
         "Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]

NAKSHATRAS = ["Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra",
              "Punarvasu","Pushya","Ashlesha","Magha","Purva Phalguni",
              "Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha",
              "Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Shravana",
              "Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati"]

NAK_SIZE = 360 / 27        # 13.333 degrees
PADA_SIZE = NAK_SIZE / 4   # 3.333 degrees


def to_julian_day(local_dt: datetime, tz_name: str) -> float:
    """Local birth time + timezone name -> Julian Day (UT)."""
    aware = local_dt.replace(tzinfo=ZoneInfo(tz_name))   # 1. attach the timezone
    utc = aware.astimezone(ZoneInfo("UTC"))              # 2. convert to UTC
    hour = utc.hour + utc.minute / 60                    # 3. decimal hour
    return swe.julday(utc.year, utc.month, utc.day, hour)


def longitude_to_sign(lon: float) -> tuple[str, float]:
    lon = lon % 360              # keep the value inside 0 to 360
    index = int(lon // 30)       # which 30° block (0 = Aries ... 11 = Pisces)
    degree = lon % 30            # how far into that block
    return SIGNS[index], degree


def planet_position(jd: float, planet_id: int) -> dict:
    """Return sign, degree and retrograde flag for one planet."""
    swe.set_sid_mode(swe.SIDM_LAHIRI) 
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
    
def longitude_to_nakshatra(lon: float) -> tuple[str, int]:
    """Longitude -> (nakshatra name, pada 1 to 4)."""
    lon = lon % 360
    n_index = int(lon // NAK_SIZE)         # which 13.33° street
    into = lon - n_index * NAK_SIZE        # how far into that street
    pada = int(into // PADA_SIZE) + 1      # which quarter, counted from 1
    return NAKSHATRAS[n_index], pada
    # TODO 4:

PLANETS = [("Sun", swe.SUN), ("Moon", swe.MOON), ("Mars", swe.MARS),
           ("Mercury", swe.MERCURY), ("Jupiter", swe.JUPITER),
           ("Venus", swe.VENUS), ("Saturn", swe.SATURN),
           ("Rahu", swe.MEAN_NODE)]

def all_planets(jd: float) -> dict:
    chart = {}
    for name, pid in PLANETS:
        chart[name] = planet_position(jd, pid)

    # Ketu is always exactly opposite Rahu (180° away)
    rahu_lon = chart["Rahu"]["longitude"]
    ketu_lon = (rahu_lon + 180) % 360
    sign, degree = longitude_to_sign(ketu_lon)
    chart["Ketu"] = {"sign": sign, "degree": degree,
                     "longitude": ketu_lon, "retrograde": True}

    # add nakshatra and pada to every entry
    for name in chart:
        nak, pada = longitude_to_nakshatra(chart[name]["longitude"])
        chart[name]["nakshatra"] = nak
        chart[name]["pada"] = pada
    return chart
    # TODO 5

def lagna(jd: float, lat: float, lon: float) -> dict:
    """Ascendant in the sidereal zodiac. lat/lon in degrees (east and north are positive)."""
     swe.set_sid_mode(swe.SIDM_LAHIRI)   
    cusps, ascmc = swe.houses_ex(jd, lat, lon, b'W', swe.FLG_SIDEREAL)
    asc = ascmc[0]                       # ascendant longitude
    sign, degree = longitude_to_sign(asc)
    nak, pada = longitude_to_nakshatra(asc)
    return {"sign": sign, "degree": degree, "longitude": asc,
            "nakshatra": nak, "pada": pada}

def house_of(planet_longitude: float, lagna_longitude: float) -> int:
    """Whole Sign house number (1 to 12)."""
    planet_sign = int(planet_longitude % 360 // 30)
    lagna_sign = int(lagna_longitude % 360 // 30)
    return (planet_sign - lagna_sign) % 12 + 1

def build_chart(date_, time_, tz_name, lat, lon):
    """date_ = (year, month, day); time_ = (hour, minute) or None if unknown."""
    y, m, d = date_
    known = time_ is not None
    h, mi = time_ if known else (12, 0)           # unknown: use local noon
    jd = to_julian_day(datetime(y, m, d, h, mi), tz_name)

    chart = {"time_known": known, "planets": all_planets(jd)}

    if known:
        chart["lagna"] = lagna(jd, lat, lon)
        for p in chart["planets"].values():
            p["house"] = house_of(p["longitude"], chart["lagna"]["longitude"])
    else:
        chart["lagna"] = None                      # not available without a birth time
        start = all_planets(to_julian_day(datetime(y, m, d, 0, 0), tz_name))
        end = all_planets(to_julian_day(datetime(y, m, d, 23, 59), tz_name))
        for name, p in chart["planets"].items():
            p["house"] = None
            p["sign_certain"] = start[name]["sign"] == end[name]["sign"]
            p["nakshatra_certain"] = start[name]["nakshatra"] == end[name]["nakshatra"]
    return chart