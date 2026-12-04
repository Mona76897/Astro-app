import swisseph as swe
from chart import planet_position

jd = 2451545.0
swe.set_sid_mode(swe.SIDM_LAHIRI)
print("Ayanamsa:", swe.get_ayanamsa_ut(jd))
print("Sun:", planet_position(jd, swe.SUN))
print("Moon:", planet_position(jd, swe.MOON))

from datetime import datetime
from chart import to_julian_day


jd = to_julian_day(datetime(1995, 8, 15, 6, 30), "Asia/Kolkata")
print("Julian Day:", jd)

for name, pid in [("Sun", swe.SUN), ("Moon", swe.MOON), ("Saturn", swe.SATURN)]:
    print(name, planet_position(jd, pid))

from chart import all_planets

chart = all_planets(jd)
for name, p in chart.items():
    print(name, p["sign"], round(p["degree"], 2), p["nakshatra"], p["pada"],
          "R" if p["retrograde"] else "")