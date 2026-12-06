from datetime import datetime
from chart import to_julian_day, all_planets, lagna, house_of

# Priya: 15 Aug 1995, 6:30 AM, Coimbatore (11.0168 N, 76.9558 E)
jd = to_julian_day(datetime(1995, 8, 15, 6, 30), "Asia/Kolkata")
print("Julian Day:", jd)
print()

l = lagna(jd, 11.0168, 76.9558)
print(f"Lagna: {l['sign']} {l['degree']:.2f}  {l['nakshatra']} pada {l['pada']}")
print()

print(f"{'Planet':8} {'Sign':12} {'Degree':>7}  {'Nakshatra':18} {'Pada':>4} {'House':>5}  R")
for name, p in all_planets(jd).items():
    house = house_of(p["longitude"], l["longitude"])
    retro = "R" if p["retrograde"] else ""
    print(f"{name:8} {p['sign']:12} {p['degree']:7.2f}  {p['nakshatra']:18} {p['pada']:>4} {house:>5}  {retro}")