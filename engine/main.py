from datetime import date, time
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from chart import build_chart

app = FastAPI(title="Astro Engine")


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