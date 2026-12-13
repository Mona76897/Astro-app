from datetime import date, time
from typing import Optional
from pathlib import Path
from fastapi.responses import FileResponse

from fastapi import FastAPI, HTTPException,Query
from pydantic import BaseModel, Field
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from places import search_places

from chart import build_chart

app = FastAPI(title="Astro Engine")
PAGE = Path(__file__).parent / "static" / "index.html"


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(PAGE)

class ChartRequest(BaseModel):
    birth_date: date                       # "1995-08-15"
    birth_time: Optional[time] = None      # "06:30", or leave out if unknown
    timezone: str                          # "Asia/Kolkata"
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chart")
def chart(req: ChartRequest):
    try:
        ZoneInfo(req.timezone)
    except ZoneInfoNotFoundError:
        raise HTTPException(status_code=422, detail=f"Unknown timezone: {req.timezone}")

    d = req.birth_date
    t = (req.birth_time.hour, req.birth_time.minute) if req.birth_time else None
    return build_chart((d.year, d.month, d.day), t, req.timezone,
                       req.latitude, req.longitude)

@app.get("/places")
def places(q: str = Query(min_length=2, max_length=100)):
    """Search a place name. Returns up to 5 matches with coordinates and timezone."""
    try:
        return list(search_places(q.strip()))
    except Exception:
        raise HTTPException(status_code=502, detail="Place search is unavailable right now")

LEARN_FILE = Path(__file__).parent / "static" / "learn.json"


@app.get("/learn.json", include_in_schema=False)
def learn_content():
    return FileResponse(LEARN_FILE, media_type="application/json")

def test_learn_content():
    from chart import NAKSHATRAS
    r = TestClient(app).get("/learn.json")
    assert r.status_code == 200
    data = r.json()
    assert [n["name"] for n in data["nakshatras"]] == NAKSHATRAS
    assert data["nakshatras"][26]["lord"] == "Mercury"

REFLECTIONS_FILE = Path(__file__).parent / "static" / "reflections.json"


@app.get("/reflections.json", include_in_schema=False)
def reflections_content():
    return FileResponse(REFLECTIONS_FILE, media_type="application/json")

    