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


def test_priya_matches_astrosage():
    # Verified against AstroSage (Lahiri, mean node), 15 Aug 1995, 6:30 AM, Coimbatore
    jd = to_julian_day(datetime(1995, 8, 15, 6, 30), "Asia/Kolkata")
    chart = all_planets(jd)
    expected = {
        "Sun":     ("Cancer",    27.971, "Ashlesha", 4),
        "Moon":    ("Pisces",    22.786, "Revati", 2),
        "Mars":    ("Virgo",     21.235, "Hasta", 4),
        "Mercury": ("Leo",       15.001, "Purva Phalguni", 1),
        "Jupiter": ("Scorpio",   11.992, "Anuradha", 3),
        "Venus":   ("Cancer",    26.334, "Ashlesha", 3),
        "Saturn":  ("Aquarius",  29.693, "Purva Bhadrapada", 3),
        "Rahu":    ("Libra",      5.995, "Chitra", 4),
        "Ketu":    ("Aries",      5.995, "Ashwini", 2),
    }
    for name, (sign, deg, nak, pada) in expected.items():
        p = chart[name]
        assert p["sign"] == sign, name
        assert abs(p["degree"] - deg) < 0.05, name
        assert p["nakshatra"] == nak, name
        assert p["pada"] == pada, name
    assert chart["Saturn"]["retrograde"] is True

from chart import lagna, house_of

def test_priya_lagna_and_houses():
    # Coimbatore 11.0168 N, 76.9558 E; AstroSage shows Lagna Leo 1°33' at 6:30:30
    jd = to_julian_day(datetime(1995, 8, 15, 6, 30), "Asia/Kolkata")
    l = lagna(jd, 11.0168, 76.9558)
    assert l["sign"] == "Leo"
    assert l["nakshatra"] == "Magha" and l["pada"] == 1
    assert 1.3 < l["degree"] < 1.7

    chart = all_planets(jd)
    assert house_of(chart["Moon"]["longitude"], l["longitude"]) == 8
    assert house_of(chart["Saturn"]["longitude"], l["longitude"]) == 7
    assert house_of(chart["Sun"]["longitude"], l["longitude"]) == 12

from chart import build_chart

def test_unknown_time_hides_lagna_and_houses():
    c = build_chart((1995, 8, 15), None, "Asia/Kolkata", 11.0168, 76.9558)
    assert c["time_known"] is False
    assert c["lagna"] is None
    assert c["planets"]["Sun"]["house"] is None
    assert c["planets"]["Sun"]["sign_certain"] is True
    assert c["planets"]["Moon"]["sign_certain"] is False

def test_known_time_gives_lagna():
    c = build_chart((1995, 8, 15), (6, 30), "Asia/Kolkata", 11.0168, 76.9558)
    assert c["lagna"]["sign"] == "Leo"
    assert c["planets"]["Moon"]["house"] == 8

def test_india_wartime_1943():
    # In June 1943 India clocks were at +6:30, so 12:00 local = 05:30 UTC
    local = to_julian_day(datetime(1943, 6, 15, 12, 0), "Asia/Kolkata")
    utc = to_julian_day(datetime(1943, 6, 15, 5, 30), "UTC")
    assert abs(local - utc) < 1e-9

def test_india_normal_1985():
    # Normal +5:30, so 12:00 local = 06:30 UTC
    local = to_julian_day(datetime(1985, 6, 15, 12, 0), "Asia/Kolkata")
    utc = to_julian_day(datetime(1985, 6, 15, 6, 30), "UTC")
    assert abs(local - utc) < 1e-9

def test_london_summer_vs_winter():
    # Summer: +1:00 (12:00 local = 11:00 UTC). Winter: +0:00 (12:00 = 12:00 UTC)
    summer = to_julian_day(datetime(1995, 8, 15, 12, 0), "Europe/London")
    summer_utc = to_julian_day(datetime(1995, 8, 15, 11, 0), "UTC")
    winter = to_julian_day(datetime(1995, 1, 15, 12, 0), "Europe/London")
    winter_utc = to_julian_day(datetime(1995, 1, 15, 12, 0), "UTC")
    assert abs(summer - summer_utc) < 1e-9
    assert abs(winter - winter_utc) < 1e-9

from fastapi.testclient import TestClient
from main import app

def test_api_uses_lahiri():
    client = TestClient(app)
    r = client.post("/chart", json={
        "birth_date": "1995-08-15", "birth_time": "06:30",
        "timezone": "Asia/Kolkata", "latitude": 11.0168, "longitude": 76.9558})
    assert r.status_code == 200
    data = r.json()
    assert abs(data["planets"]["Sun"]["degree"] - 27.96) < 0.05
    assert abs(data["lagna"]["degree"] - 1.46) < 0.05

def test_home_page_loads():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    assert "Birth chart" in r.text
    assert "தமிழ்" in r.text

def test_timezone_for():
    from places import timezone_for
    assert timezone_for(51.5074, -0.1278) == "Europe/London"
    assert timezone_for(11.0168, 76.9558) == "Asia/Kolkata"


def test_places_endpoint(monkeypatch):
    import places
    monkeypatch.setattr(places, "_geocode", lambda q: [
        {"display_name": "Coimbatore, Tamil Nadu, India", "lat": "11.0018", "lon": "76.9629"}])
    places.search_places.cache_clear()
    r = TestClient(app).get("/places", params={"q": "Coimbatore"})
    assert r.status_code == 200
    assert r.json()[0]["timezone"] == "Asia/Kolkata"

def test_home_page_loads():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    assert "Birth chart" in r.text
    assert "How it works" in r.text

def test_reflections_are_safe_and_complete():
    from chart import SIGNS
    d = TestClient(app).get("/reflections.json").json()["moon"]
    assert list(d.keys()) == SIGNS
    banned_en = ["you will", "will happen", "definitely", "guaranteed", "certain to", "death",
                 "die ", "disease", "illness", "divorce", "accident", "lose money", "bad luck", "cursed", "doom"]
    banned_ta = ["நிச்சயம்", "மரணம்", "நோய்", "விவாகரத்து", "விபத்து", "சாபம்"]
    for s, e in d.items():
        for lang, banned in (("en", banned_en), ("ta", banned_ta)):
            t = (e[lang]["text"] + " " + e[lang]["question"]).lower()
            assert e[lang]["text"] and e[lang]["question"], (s, lang)
            assert not any(b in t for b in banned), (s, lang)