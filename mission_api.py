"""
Mission Planning REST API — FastAPI server on port 8504.
Exposes all mission_tools functions as HTTP endpoints callable from NemoClaw.
NemoClaw sandbox reaches this via http://host.openshell.internal:8504
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import uvicorn

from mission_tools import (
    _calculate_fuel_burn,
    _check_weather_window,
    _plan_multi_leg_route,
    _assess_threat_environment,
    _calculate_time_on_station,
    _find_divert_airfield,
    _generate_misrep,
)

app = FastAPI(
    title="Naval Mission Planning API",
    description="Air-gapped mission planning tools for Sea-Air-Space 2026. Callable from NemoClaw via host.openshell.internal:8504",
    version="1.0.0",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class FuelBurnRequest(BaseModel):
    aircraft_type: str = Field(..., example="P-8")
    distance_nm: float = Field(..., example=500)
    speed_kts: float = Field(..., example=340)
    payload_lbs: float = Field(0.0, example=0)

class WeatherRequest(BaseModel):
    location: str = Field(..., example="Persian Gulf")
    date_utc: str = Field(..., example="2026-05-10")
    operation_type: str = Field("general", example="flight_ops")

class Waypoint(BaseModel):
    name: str
    lat: float
    lon: float

class RouteRequest(BaseModel):
    aircraft_type: str = Field(..., example="P-8")
    waypoints: List[Waypoint] = Field(..., min_length=2)
    speed_kts: float = Field(..., example=340)
    payload_lbs: float = Field(0.0)

class ThreatRequest(BaseModel):
    location: str = Field(..., example="South China Sea")
    date_utc: str = Field(..., example="2026-05-10")
    asset_type: str = Field("aircraft", example="aircraft")

class TOSRequest(BaseModel):
    aircraft_type: str = Field(..., example="MH-60R")
    fuel_onboard_lbs: float = Field(..., example=2800)
    bingo_fuel_lbs: float = Field(..., example=800)
    reserve_pct: float = Field(10.0)

class DivertRequest(BaseModel):
    current_location: str = Field(..., example="Persian Gulf Sector 3")
    aircraft_type: str = Field(..., example="F/A-18")
    fuel_remaining_lbs: float = Field(..., example=4000)
    speed_kts: float = Field(0.0)

class MisrepRequest(BaseModel):
    mission_type: str = Field(..., example="ISR")
    aircraft_type: str = Field(..., example="P-8")
    callsign: str = Field(..., example="HAWKEYE 11")
    location: str = Field(..., example="Arabian Sea")
    date_utc: str = Field(..., example="2026-05-10")
    duration_hr: float = Field(..., example=4.5)
    results: str = Field(..., example="Area surveilled, no contacts.")
    fuel_remaining_lbs: float = Field(0.0)


@app.get("/", tags=["info"])
def root():
    return {
        "service": "Naval Mission Planning API",
        "version": "1.0.0",
        "endpoints": [
            "/tools/fuel-burn",
            "/tools/weather-window",
            "/tools/route-plan",
            "/tools/threat-assessment",
            "/tools/time-on-station",
            "/tools/divert-airfield",
            "/tools/misrep",
            "/tools/list",
        ],
        "nemoclaw_host": "http://host.openshell.internal:8504",
        "docs": "http://localhost:8504/docs",
    }

@app.get("/tools/list", tags=["info"])
def list_tools():
    return {"tools": [
        {"name": "fuel-burn",        "method": "POST", "path": "/tools/fuel-burn",        "desc": "Estimate fuel burn for a mission leg"},
        {"name": "weather-window",   "method": "POST", "path": "/tools/weather-window",   "desc": "GO/NO-GO weather assessment"},
        {"name": "route-plan",       "method": "POST", "path": "/tools/route-plan",       "desc": "Multi-leg route planning with cumulative fuel"},
        {"name": "threat-assessment","method": "POST", "path": "/tools/threat-assessment","desc": "OPFOR threat tier and active systems"},
        {"name": "time-on-station",  "method": "POST", "path": "/tools/time-on-station",  "desc": "Loiter time from fuel state"},
        {"name": "divert-airfield",  "method": "POST", "path": "/tools/divert-airfield",  "desc": "Nearest divert airfields in range"},
        {"name": "misrep",           "method": "POST", "path": "/tools/misrep",           "desc": "Generate structured mission report"},
    ]}

@app.post("/tools/fuel-burn", tags=["planning"])
def fuel_burn(req: FuelBurnRequest):
    return _calculate_fuel_burn(req.aircraft_type, req.distance_nm, req.speed_kts, req.payload_lbs)

@app.post("/tools/weather-window", tags=["planning"])
def weather_window(req: WeatherRequest):
    return _check_weather_window(req.location, req.date_utc, req.operation_type)

@app.post("/tools/route-plan", tags=["planning"])
def route_plan(req: RouteRequest):
    waypoints = [{"name": w.name, "lat": w.lat, "lon": w.lon} for w in req.waypoints]
    return _plan_multi_leg_route(req.aircraft_type, waypoints, req.speed_kts, req.payload_lbs)

@app.post("/tools/threat-assessment", tags=["planning"])
def threat_assessment(req: ThreatRequest):
    return _assess_threat_environment(req.location, req.date_utc, req.asset_type)

@app.post("/tools/time-on-station", tags=["planning"])
def time_on_station(req: TOSRequest):
    return _calculate_time_on_station(req.aircraft_type, req.fuel_onboard_lbs, req.bingo_fuel_lbs, req.reserve_pct)

@app.post("/tools/divert-airfield", tags=["planning"])
def divert_airfield(req: DivertRequest):
    return _find_divert_airfield(req.current_location, req.aircraft_type, req.fuel_remaining_lbs, req.speed_kts)

@app.post("/tools/misrep", tags=["reporting"])
def misrep(req: MisrepRequest):
    return _generate_misrep(
        req.mission_type, req.aircraft_type, req.callsign,
        req.location, req.date_utc, req.duration_hr,
        req.results, req.fuel_remaining_lbs,
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8504, log_level="info")
