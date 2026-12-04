import swisseph as swe
from chart import planet_position

jd = 2451545.0
swe.set_sid_mode(swe.SIDM_LAHIRI)
print("Ayanamsa:", swe.get_ayanamsa_ut(jd))
print("Sun:", planet_position(jd, swe.SUN))
print("Moon:", planet_position(jd, swe.MOON))