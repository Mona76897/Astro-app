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