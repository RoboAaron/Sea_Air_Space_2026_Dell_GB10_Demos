"""
Shared naval aviation mission planning tool functions.
Imported by demo4_agent.py (LangGraph @tool wrappers) and mission_api.py (FastAPI endpoints).
"""
import hashlib
import json
import math


# ── Aircraft data ──────────────────────────────────────────────────────────────

AIRCRAFT = {
    "f/a-18":  dict(burn_lph=8_500, fuel_cap_lbs=14_400, max_speed=1_030, cruise=480, range_nm=1_089),
    "p-8":     dict(burn_lph=6_200, fuel_cap_lbs=85_000, max_speed=490,   cruise=340, range_nm=4_400),
    "mh-60r":  dict(burn_lph=1_150, fuel_cap_lbs=3_400,  max_speed=180,   cruise=130, range_nm=430),
    "v-22":    dict(burn_lph=2_800, fuel_cap_lbs=13_700, max_speed=280,   cruise=240, range_nm=950),
    "e-2":     dict(burn_lph=2_100, fuel_cap_lbs=12_400, max_speed=370,   cruise=300, range_nm=1_462),
    "f-35c":   dict(burn_lph=9_200, fuel_cap_lbs=18_500, max_speed=1_200, cruise=590, range_nm=1_200),
    "ea-18g":  dict(burn_lph=8_800, fuel_cap_lbs=14_400, max_speed=1_030, cruise=480, range_nm=1_090),
    "mq-4c":   dict(burn_lph=300,   fuel_cap_lbs=2_600,  max_speed=330,   cruise=290, range_nm=8_200),
    "mh-53e":  dict(burn_lph=1_900, fuel_cap_lbs=6_900,  max_speed=170,   cruise=150, range_nm=990),
}

def _get_aircraft(aircraft_type: str) -> dict:
    key = aircraft_type.lower().replace(" ", "").replace("-", "").replace("/", "")
    # try exact match first
    for k, v in AIRCRAFT.items():
        if k.replace("/", "").replace("-", "") == key:
            return k, v
    return "generic", dict(burn_lph=3_500, fuel_cap_lbs=10_000, max_speed=400, cruise=300, range_nm=800)


# ── Tool functions ─────────────────────────────────────────────────────────────

def _calculate_fuel_burn(
    aircraft_type: str,
    distance_nm: float,
    speed_kts: float,
    payload_lbs: float = 0.0,
) -> dict:
    """Estimate fuel burn for a single mission leg."""
    ac_key, ac = _get_aircraft(aircraft_type)
    burn_rate = ac["burn_lph"]
    payload_penalty = 1.0 + (payload_lbs / 50_000) * 0.12
    flight_hours = distance_nm / max(speed_kts, 1)
    burn_lbs = burn_rate * flight_hours * payload_penalty
    reserve_lbs = burn_rate * 0.5 * payload_penalty
    return {
        "aircraft": aircraft_type,
        "distance_nm": round(distance_nm, 1),
        "speed_kts": speed_kts,
        "flight_time_hr": round(flight_hours, 2),
        "fuel_burn_lbs": round(burn_lbs),
        "fuel_burn_gal": round(burn_lbs / 6.7),
        "reserve_lbs": round(reserve_lbs),
        "total_with_reserve_lbs": round(burn_lbs + reserve_lbs),
        "fuel_cap_lbs": ac["fuel_cap_lbs"],
        "feasible": (burn_lbs + reserve_lbs) <= ac["fuel_cap_lbs"],
    }


def _check_weather_window(
    location: str,
    date_utc: str,
    operation_type: str = "general",
) -> dict:
    """Return GO/NO-GO weather assessment for a naval location and date."""
    seed = int(hashlib.md5(f"{location}{date_utc}".encode()).hexdigest()[:8], 16)
    wind_kts   = 8  + (seed % 25)
    wave_ft    = 1  + (seed % 8)
    ceiling_ft = 800 + (seed % 12) * 200
    visibility = 2  + (seed % 9)
    precip_pct = seed % 60
    THRESHOLDS = {
        "flight_ops":  dict(wind=25, wave=6,  ceil=1000, vis=3),
        "surface_ops": dict(wind=35, wave=10, ceil=9999, vis=1),
        "amphibious":  dict(wind=20, wave=4,  ceil=9999, vis=2),
        "general":     dict(wind=30, wave=8,  ceil=500,  vis=1),
    }
    th = THRESHOLDS.get(operation_type, THRESHOLDS["general"])
    limiting = []
    if wind_kts   > th["wind"]: limiting.append(f"winds {wind_kts}kts > {th['wind']}kt limit")
    if wave_ft    > th["wave"]: limiting.append(f"seas {wave_ft}ft > {th['wave']}ft limit")
    if ceiling_ft < th["ceil"]: limiting.append(f"ceiling {ceiling_ft}ft < {th['ceil']}ft min")
    if visibility < th["vis"]:  limiting.append(f"vis {visibility}nm < {th['vis']}nm min")
    status = "GO" if not limiting else "NO-GO"
    return {
        "location": location, "date_utc": date_utc, "operation_type": operation_type,
        "status": status, "wind_kts": wind_kts, "wave_height_ft": wave_ft,
        "ceiling_ft": ceiling_ft, "visibility_nm": visibility,
        "precip_probability_pct": precip_pct, "limiting_factors": limiting,
        "advisory": "Conditions support planned operations." if status == "GO"
                    else "Operations not recommended: " + "; ".join(limiting),
    }


def _plan_multi_leg_route(
    aircraft_type: str,
    waypoints: list,
    speed_kts: float,
    payload_lbs: float = 0.0,
) -> dict:
    """
    Plan a multi-leg route given a list of waypoints.
    waypoints: list of {"name": str, "lat": float, "lon": float}
    Returns per-leg breakdown + totals + feasibility.
    """
    ac_key, ac = _get_aircraft(aircraft_type)
    burn_rate = ac["burn_lph"]
    payload_penalty = 1.0 + (payload_lbs / 50_000) * 0.12
    reserve_lbs = burn_rate * 0.5 * payload_penalty

    legs = []
    total_dist = total_fuel = total_time = 0.0

    for i in range(len(waypoints) - 1):
        a, b = waypoints[i], waypoints[i + 1]
        dlat = math.radians(b["lat"] - a["lat"])
        dlon = math.radians(b["lon"] - a["lon"])
        rlat_a = math.radians(a["lat"])
        rlat_b = math.radians(b["lat"])
        hav = math.sin(dlat/2)**2 + math.cos(rlat_a)*math.cos(rlat_b)*math.sin(dlon/2)**2
        dist_nm = 2 * math.asin(math.sqrt(hav)) * 3440.065
        hours = dist_nm / max(speed_kts, 1)
        fuel  = burn_rate * hours * payload_penalty
        legs.append({
            "from": a["name"], "to": b["name"],
            "distance_nm": round(dist_nm, 1),
            "flight_time_hr": round(hours, 2),
            "fuel_burn_lbs": round(fuel),
        })
        total_dist  += dist_nm
        total_fuel  += fuel
        total_time  += hours

    total_required = total_fuel + reserve_lbs
    return {
        "aircraft": aircraft_type,
        "speed_kts": speed_kts,
        "legs": legs,
        "total_distance_nm": round(total_dist, 1),
        "total_flight_time_hr": round(total_time, 2),
        "total_fuel_burn_lbs": round(total_fuel),
        "reserve_lbs": round(reserve_lbs),
        "total_required_lbs": round(total_required),
        "fuel_capacity_lbs": ac["fuel_cap_lbs"],
        "feasible": total_required <= ac["fuel_cap_lbs"],
        "margin_lbs": round(ac["fuel_cap_lbs"] - total_required),
    }


def _assess_threat_environment(
    location: str,
    date_utc: str,
    asset_type: str = "aircraft",
) -> dict:
    """
    Assess the threat environment for a given location and date.
    Returns threat tier, active systems, and recommended TTPs.
    """
    seed = int(hashlib.md5(f"{location}{date_utc}{asset_type}".encode()).hexdigest()[:8], 16)
    tier_idx = seed % 4
    tiers = ["LOW", "MEDIUM", "HIGH", "SEVERE"]
    tier = tiers[tier_idx]

    all_threats = {
        "aircraft": ["SA-11 Buk", "SA-15 TOR", "Manpads", "MiG-29", "Su-27", "AAA 57mm"],
        "surface":  ["Sea mines", "Fast attack craft", "ASCM batteries", "Coastal artillery"],
        "subsurface": ["Kilo-class SSK", "Midget submarine", "Bottom mines"],
    }
    threat_pool = all_threats.get(asset_type, all_threats["aircraft"])
    n_active = [0, 1, 2, 3][tier_idx]
    active_systems = [threat_pool[i % len(threat_pool)] for i in range(seed % 6, seed % 6 + n_active)]

    ttps = {
        "LOW":    ["Standard routing", "Maintain altitude", "EMCON optional"],
        "MEDIUM": ["Avoid threat rings", "EMCON Alpha", "Jamming pods recommended", "Escort recommended"],
        "HIGH":   ["SEAD required", "EMCON Charlie", "Standoff weapons only", "Low-level ingress"],
        "SEVERE": ["SEAD required", "EW escort mandatory", "Night ops only", "Minimum exposure time", "EMCON Charlie"],
    }
    return {
        "location": location,
        "date_utc": date_utc,
        "asset_type": asset_type,
        "threat_tier": tier,
        "active_systems": active_systems,
        "recommended_ttps": ttps[tier],
        "advisory": f"Threat tier {tier} — {len(active_systems)} active system(s) identified.",
    }


def _calculate_time_on_station(
    aircraft_type: str,
    fuel_onboard_lbs: float,
    bingo_fuel_lbs: float,
    reserve_pct: float = 10.0,
) -> dict:
    """
    Calculate maximum loiter/time-on-station given current fuel state.
    bingo_fuel_lbs: minimum fuel to return to base.
    reserve_pct: additional safety reserve percentage.
    """
    ac_key, ac = _get_aircraft(aircraft_type)
    burn_rate = ac["burn_lph"]
    reserve_lbs = fuel_onboard_lbs * (reserve_pct / 100.0)
    usable_lbs = fuel_onboard_lbs - bingo_fuel_lbs - reserve_lbs
    tos_hours = max(0.0, usable_lbs / burn_rate)
    tos_minutes = tos_hours * 60
    return {
        "aircraft": aircraft_type,
        "fuel_onboard_lbs": fuel_onboard_lbs,
        "bingo_fuel_lbs": bingo_fuel_lbs,
        "reserve_lbs": round(reserve_lbs),
        "usable_for_tos_lbs": round(usable_lbs),
        "time_on_station_hr": round(tos_hours, 2),
        "time_on_station_min": round(tos_minutes),
        "advisory": f"{round(tos_minutes)} minutes on station available before bingo." if tos_minutes > 0
                    else "WARNING: Insufficient fuel for on-station time — return to base immediately.",
    }


def _find_divert_airfield(
    current_location: str,
    aircraft_type: str,
    fuel_remaining_lbs: float,
    speed_kts: float = 0.0,
) -> dict:
    """
    Identify nearest suitable divert airfields given current fuel state.
    Returns ranked options with fuel margin.
    """
    ac_key, ac = _get_aircraft(aircraft_type)
    if speed_kts <= 0:
        speed_kts = ac["cruise"]
    burn_rate = ac["burn_lph"]
    reserve_lbs = burn_rate * 0.2
    usable_lbs = fuel_remaining_lbs - reserve_lbs
    max_range_nm = max(0.0, (usable_lbs / burn_rate) * speed_kts)

    AIRFIELDS = [
        dict(name="NAS Bahrain",        region="Persian Gulf",     dist_nm=0,   rwy_ft=9000, services=["fuel","arming","med"]),
        dict(name="Al Dhafra AB",       region="Persian Gulf",     dist_nm=120, rwy_ft=12000,services=["fuel","arming"]),
        dict(name="Diego Garcia",       region="Indian Ocean",     dist_nm=940, rwy_ft=12000,services=["fuel","arming","med"]),
        dict(name="Kadena AB",          region="Western Pacific",  dist_nm=0,   rwy_ft=12100,services=["fuel","arming","med"]),
        dict(name="Andersen AFB Guam",  region="Western Pacific",  dist_nm=350, rwy_ft=11278,services=["fuel","arming"]),
        dict(name="NAS Sigonella",      region="Mediterranean",    dist_nm=0,   rwy_ft=8000, services=["fuel","med"]),
        dict(name="Rota NAS",           region="Mediterranean",    dist_nm=550, rwy_ft=11500,services=["fuel","arming","med"]),
        dict(name="NSF Thurmont",       region="North Atlantic",   dist_nm=200, rwy_ft=9000, services=["fuel"]),
        dict(name="NAS Jacksonville",   region="Continental US",   dist_nm=0,   rwy_ft=10000,services=["fuel","arming","med"]),
        dict(name="NAS North Island",   region="Continental US",   dist_nm=280, rwy_ft=8000, services=["fuel","arming","med"]),
    ]
    seed = int(hashlib.md5(current_location.encode()).hexdigest()[:8], 16)

    options = []
    for i, af in enumerate(AIRFIELDS):
        dist = af["dist_nm"] + (seed % 80) + i * 15
        fuel_needed = (dist / speed_kts) * burn_rate
        margin = usable_lbs - fuel_needed
        if dist <= max_range_nm:
            options.append({
                "airfield": af["name"],
                "region": af["region"],
                "distance_nm": round(dist),
                "fuel_needed_lbs": round(fuel_needed),
                "margin_lbs": round(margin),
                "runway_ft": af["rwy_ft"],
                "services": af["services"],
                "status": "IN RANGE" if margin > 0 else "MARGINAL",
            })

    options.sort(key=lambda x: x["distance_nm"])
    return {
        "current_location": current_location,
        "aircraft": aircraft_type,
        "fuel_remaining_lbs": fuel_remaining_lbs,
        "max_range_nm": round(max_range_nm),
        "diverts_in_range": options[:5],
        "advisory": f"{len(options)} divert option(s) within range." if options
                    else "WARNING: No suitable diverts in range — declare emergency.",
    }


def _generate_misrep(
    mission_type: str,
    aircraft_type: str,
    callsign: str,
    location: str,
    date_utc: str,
    duration_hr: float,
    results: str,
    fuel_remaining_lbs: float = 0.0,
) -> dict:
    """
    Generate a structured mission report (MISREP) in standard naval format.
    """
    import datetime
    return {
        "classification": "UNCLASSIFIED // FOUO",
        "report_type": "MISREP",
        "dtg": date_utc.replace("-", "") + "Z",
        "unit": callsign,
        "mission_type": mission_type.upper(),
        "aircraft": aircraft_type,
        "area_of_operations": location,
        "mission_duration_hr": round(duration_hr, 1),
        "fuel_state_lbs": fuel_remaining_lbs,
        "results_summary": results,
        "status": "COMPLETE",
        "narrative": (
            f"{callsign} completed {mission_type.upper()} mission in {location} area. "
            f"Duration: {round(duration_hr, 1)} hours. {results} "
            f"Fuel state on recovery: {round(fuel_remaining_lbs)} lbs."
        ),
        "recommended_follow_on": "BDA required" if "strike" in mission_type.lower()
                                  else "Debrief crew within 4 hours",
    }
