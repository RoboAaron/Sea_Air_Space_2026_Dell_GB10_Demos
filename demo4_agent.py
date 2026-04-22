"""Demo 4: Agentic mission planner — LangGraph ReAct + llama3.1:8b (port 8503)"""
import os
import json
from typing import Annotated

import streamlit as st
from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from mission_tools import (
    _calculate_fuel_burn,
    _check_weather_window,
    _plan_multi_leg_route,
    _assess_threat_environment,
    _calculate_time_on_station,
    _find_divert_airfield,
    _generate_misrep,
)

OLLAMA_BASE  = os.getenv("OLLAMA_HOST", "http://localhost:11434")
AGENT_MODEL  = os.getenv("AGENT_MODEL", "llama3.1:8b-instruct-q4_K_M")

# ── tools ─────────────────────────────────────────────────────────────────────

@tool
def calculate_fuel_burn(
    aircraft_type: str,
    distance_nm: float,
    speed_kts: float,
    payload_lbs: float = 0.0,
) -> str:
    """Calculate estimated fuel burn for a naval aviation mission leg.

    Args:
        aircraft_type: Aircraft type (e.g. 'F/A-18', 'P-8', 'MH-60R', 'V-22', 'F-35C', 'EA-18G', 'MQ-4C', 'MH-53E', 'E-2')
        distance_nm: Distance in nautical miles
        speed_kts: Cruise speed in knots
        payload_lbs: Additional payload weight in pounds (default 0)
    """
    return json.dumps(_calculate_fuel_burn(aircraft_type, distance_nm, speed_kts, payload_lbs))


@tool
def check_weather_window(
    location: str,
    date_utc: str,
    operation_type: str = "general",
) -> str:
    """Check operational weather window for a naval location and date.

    Args:
        location: Location name or grid reference (e.g. 'Persian Gulf', 'South China Sea')
        date_utc: Date string in YYYY-MM-DD format
        operation_type: One of 'flight_ops', 'surface_ops', 'amphibious', 'general'
    """
    return json.dumps(_check_weather_window(location, date_utc, operation_type))


@tool
def plan_multi_leg_route(
    aircraft_type: str,
    waypoints_json: str,
    speed_kts: float,
    payload_lbs: float = 0.0,
) -> str:
    """Plan a multi-leg flight route with cumulative fuel and feasibility check.

    Args:
        aircraft_type: Aircraft type (e.g. 'P-8', 'F/A-18', 'V-22')
        waypoints_json: JSON array of waypoints, each with 'name', 'lat', 'lon'. Example: '[{"name":"CVN-75","lat":24.5,"lon":60.2},{"name":"NAS Bahrain","lat":26.2,"lon":50.6}]'
        speed_kts: Cruise speed in knots
        payload_lbs: Payload weight in pounds (default 0)
    """
    try:
        waypoints = json.loads(waypoints_json)
    except Exception:
        return json.dumps({"error": "waypoints_json must be a valid JSON array"})
    return json.dumps(_plan_multi_leg_route(aircraft_type, waypoints, speed_kts, payload_lbs))


@tool
def assess_threat_environment(
    location: str,
    date_utc: str,
    asset_type: str = "aircraft",
) -> str:
    """Assess the OPFOR threat environment for a location. Returns tier, active systems, and TTPs.

    Args:
        location: Location name (e.g. 'South China Sea', 'Persian Gulf', 'Black Sea')
        date_utc: Date string in YYYY-MM-DD format
        asset_type: One of 'aircraft', 'surface', 'subsurface'
    """
    return json.dumps(_assess_threat_environment(location, date_utc, asset_type))


@tool
def calculate_time_on_station(
    aircraft_type: str,
    fuel_onboard_lbs: float,
    bingo_fuel_lbs: float,
    reserve_pct: float = 10.0,
) -> str:
    """Calculate maximum loiter/time-on-station given current fuel state.

    Args:
        aircraft_type: Aircraft type (e.g. 'MH-60R', 'P-8', 'MQ-4C')
        fuel_onboard_lbs: Current fuel load in pounds
        bingo_fuel_lbs: Minimum fuel required to return to base
        reserve_pct: Safety reserve percentage (default 10.0)
    """
    return json.dumps(_calculate_time_on_station(aircraft_type, fuel_onboard_lbs, bingo_fuel_lbs, reserve_pct))


@tool
def find_divert_airfield(
    current_location: str,
    aircraft_type: str,
    fuel_remaining_lbs: float,
    speed_kts: float = 0.0,
) -> str:
    """Find nearest suitable divert airfields within fuel range.

    Args:
        current_location: Current location description (e.g. 'Persian Gulf Sector 3', 'Arabian Sea')
        aircraft_type: Aircraft type (e.g. 'F/A-18', 'P-8', 'MH-60R')
        fuel_remaining_lbs: Current fuel remaining in pounds
        speed_kts: Current speed in knots (0 = use aircraft cruise default)
    """
    return json.dumps(_find_divert_airfield(current_location, aircraft_type, fuel_remaining_lbs, speed_kts))


@tool
def generate_misrep(
    mission_type: str,
    aircraft_type: str,
    callsign: str,
    location: str,
    date_utc: str,
    duration_hr: float,
    results: str,
    fuel_remaining_lbs: float = 0.0,
) -> str:
    """Generate a structured Mission Report (MISREP) in standard naval format.

    Args:
        mission_type: Mission type (e.g. 'ISR', 'STRIKE', 'SAR', 'ASW', 'PATROL')
        aircraft_type: Aircraft type (e.g. 'P-8', 'F/A-18', 'MH-60R')
        callsign: Aircraft callsign (e.g. 'HAWKEYE 11', 'SHIELD 42')
        location: Area of operations (e.g. 'Arabian Sea', 'Persian Gulf')
        date_utc: Mission date in YYYY-MM-DD format
        duration_hr: Mission duration in hours
        results: Brief results narrative
        fuel_remaining_lbs: Fuel state on recovery in pounds (default 0)
    """
    return json.dumps(_generate_misrep(
        mission_type, aircraft_type, callsign,
        location, date_utc, duration_hr, results, fuel_remaining_lbs,
    ))


# ── agent ─────────────────────────────────────────────────────────────────────

ALL_TOOLS = [
    calculate_fuel_burn,
    check_weather_window,
    plan_multi_leg_route,
    assess_threat_environment,
    calculate_time_on_station,
    find_divert_airfield,
    generate_misrep,
]

@st.cache_resource(show_spinner="Connecting to Ollama…")
def get_agent():
    llm = ChatOllama(model=AGENT_MODEL, base_url=OLLAMA_BASE, temperature=0)
    return create_react_agent(llm, tools=ALL_TOOLS)


# ── UI ────────────────────────────────────────────────────────────────────────

st.set_page_config(page_title="Mission Planning Toolkit", page_icon="🛠️", layout="wide")
st.title("🛠️ Mission Planning Toolkit — Sea-Air-Space 2026")
st.caption(f"LangGraph ReAct · `{AGENT_MODEL}` · Air-gapped on Grace Blackwell")

with st.sidebar:
    st.header("Available Tools")
    st.markdown("""
**`calculate_fuel_burn`**  Estimate fuel for a single leg.

**`check_weather_window`**  GO/NO-GO weather for a location/date.

**`plan_multi_leg_route`**  Multi-waypoint routing with cumulative fuel.

**`assess_threat_environment`**  OPFOR threat tier, active systems, TTPs.

**`calculate_time_on_station`**  Loiter time from current fuel state.

**`find_divert_airfield`**  Nearest divert fields within fuel range.

**`generate_misrep`**  Structured mission report (MISREP).
""")
    st.markdown("---")
    st.markdown("**Example queries:**")
    examples = [
        "Can a P-8 fly 800nm to the SCS on 2026-05-10 and how much fuel will it burn at 340 kts?",
        "Plan a MH-60R SAR mission: 120nm, 130 kts, 500 lbs gear. Check Arabian Gulf weather 2026-06-01.",
        "F/A-18 strike: 450nm, 480 kts. What's the threat level in the Persian Gulf on 2026-07-15?",
        "MH-60R has 2800 lbs onboard, bingo is 800 lbs. How long can it stay on station?",
        "F/A-18 with 4000 lbs fuel in Persian Gulf Sector 3 — what are my divert options?",
        "Generate a MISREP for HAWKEYE 11, P-8 ISR mission, Arabian Sea, 2026-05-10, 4.5 hrs.",
    ]
    for ex in examples:
        if st.button(ex[:65] + ("…" if len(ex) > 65 else ""), key=ex):
            st.session_state.prefill = ex

    st.markdown("---")
    st.markdown(f"**Model:** `{AGENT_MODEL}`")
    st.markdown("**API:** `http://localhost:8504/docs`")
    if st.button("Clear conversation"):
        st.session_state.history = []
        st.rerun()

if "history" not in st.session_state:
    st.session_state.history = []

for turn in st.session_state.history:
    with st.chat_message(turn["role"]):
        if turn["role"] == "assistant" and "trace" in turn:
            with st.expander("Reasoning trace", expanded=False):
                st.code(turn["trace"], language="json")
        st.markdown(turn["content"])

prefill = st.session_state.pop("prefill", None)
query   = st.chat_input("Describe your mission planning question…") or prefill

if query:
    st.session_state.history.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    agent = get_agent()

    with st.chat_message("assistant"):
        trace_steps = []
        final_text  = ""

        with st.spinner("Agent reasoning…"):
            result = agent.invoke({"messages": [HumanMessage(content=query)]})

        messages = result.get("messages", [])

        for msg in messages:
            if isinstance(msg, AIMessage):
                if msg.tool_calls:
                    for tc in msg.tool_calls:
                        trace_steps.append({
                            "type": "tool_call",
                            "tool": tc["name"],
                            "args": tc["args"],
                        })
                elif msg.content:
                    final_text = msg.content
            elif isinstance(msg, ToolMessage):
                try:
                    parsed = json.loads(msg.content)
                except Exception:
                    parsed = msg.content
                trace_steps.append({
                    "type": "tool_result",
                    "tool": msg.name,
                    "result": parsed,
                })

        if trace_steps:
            with st.expander("Reasoning trace", expanded=True):
                st.code(json.dumps(trace_steps, indent=2), language="json")

        st.markdown(final_text or "_No response generated._")

    st.session_state.history.append({
        "role": "assistant",
        "content": final_text,
        "trace": json.dumps(trace_steps, indent=2),
    })
