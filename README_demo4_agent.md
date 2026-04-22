# Demo 4 — Mission Planning Toolkit

**Port:** 8503  
**Model:** nemotron-mini (NVIDIA) · hot-swap via `AGENT_MODEL` env var  
**Stack:** Streamlit · LangGraph · LangChain · Ollama  
**Network:** Fully air-gapped after setup

---

## What It Is

An autonomous AI agent that plans naval aviation missions by reasoning over multiple tool calls. Unlike a chatbot that answers from training data, this agent:

1. Reads your mission planning question
2. Decides which tools to call and with what parameters
3. Calls the tools, receives results, and reasons about them
4. Synthesizes a final recommendation

The full **reasoning trace** — every tool call and result — is shown in the UI so the audience can follow the agent's logic step by step.

---

## Starting the Demo

```bash
cd ~/gb10-demos
./start_demos.sh
```

Or manually:
```bash
source ~/gb10-demos/.venv/bin/activate
streamlit run ~/gb10-demos/demo4_agent.py \
  --server.port 8503 --server.headless true
```

Navigate to: **http://localhost:8503**

---

## Available Tools

The agent has access to two mission-planning tools. It decides autonomously when and how to call them.

### `calculate_fuel_burn`
Estimates fuel consumption for a mission leg.

| Parameter | Type | Description |
|---|---|---|
| `aircraft_type` | string | e.g. `F/A-18`, `P-8`, `MH-60R`, `V-22`, `E-2` |
| `distance_nm` | float | Distance in nautical miles |
| `speed_kts` | float | Cruise speed in knots |
| `payload_lbs` | float | Additional payload weight (optional) |

Returns: flight time, fuel burn (lbs + gallons), reserve fuel, total with reserve.

### `check_weather_window`
Returns a GO/NO-GO weather assessment for a location and date.

| Parameter | Type | Description |
|---|---|---|
| `location` | string | Location name or grid reference |
| `date_utc` | string | Date in `YYYY-MM-DD` format |
| `operation_type` | string | `flight_ops`, `surface_ops`, `amphibious`, or `general` |

Returns: wind, sea state, ceiling, visibility, precipitation probability, GO/NO-GO status, and a list of any limiting factors.

---

## Using the Interface

### Quick-Start Examples
Click any of the three example buttons in the **left sidebar** to run a pre-built query instantly. These are designed to show the agent calling both tools in a single session.

### Typing Your Own Query
Use the chat input at the bottom of the page. Effective queries include:
- Aircraft type and mission profile
- Distance and/or destination
- Date (for weather check)
- Specific concern (fuel margin, weather risk)

**Example queries:**
```
Can a P-8 fly 800nm to the South China Sea on 2026-05-10 
and how much fuel will it burn at 340 kts?
```
```
MH-60R SAR mission: 120nm, 130 kts, 500 lbs of rescue gear. 
Is weather acceptable in the Arabian Gulf on 2026-06-01?
```
```
Plan a V-22 insertion: 350nm, 280 kts, 4,000 lbs payload. 
Check amphibious weather for the Persian Gulf on 2026-07-20.
```

### Reading the Reasoning Trace
After each query, an expandable **"Reasoning trace"** panel appears above the final answer. It shows:

```json
[
  {
    "type": "tool_call",
    "tool": "calculate_fuel_burn",
    "args": { "aircraft_type": "P-8", "distance_nm": 800, "speed_kts": 340 }
  },
  {
    "type": "tool_result",
    "tool": "calculate_fuel_burn",
    "result": { "fuel_burn_lbs": 14588, "flight_time_hr": 2.35, ... }
  },
  ...
]
```

This is the key differentiator from a simple chatbot — the audience can see the agent reasoning in real time.

---

## Demo Flow for the Expo

**Recommended sequence:**

1. Open http://localhost:8503
2. Click a sidebar example — let it run, expand the trace panel
3. Walk the audience through the trace: *"The agent decided to call fuel burn first, then checked weather — we didn't tell it to do that, it reasoned to that order on its own"*
4. Run a custom query the audience suggests
5. Point out the GO/NO-GO decision in the weather result

**Key talking points:**
- The model runs entirely on this machine — no cloud, no API keys
- The agent decides autonomously which tools to call and in what order
- Swapping in a larger model (70B) requires one env var change, no code changes

---

## Hot-Swapping Models

```bash
# Stop the running instance
pkill -f "demo4_agent"

# Restart with 70B for deeper reasoning
AGENT_MODEL=llama3.3:70b-instruct-q4_K_M \
  streamlit run ~/gb10-demos/demo4_agent.py \
  --server.port 8503 --server.headless true &
```

---

## Architecture

```
User query
   │
   ▼
LangGraph ReAct Agent
   │  (LLM decides tool calls)
   ├──► calculate_fuel_burn() ──► structured JSON result
   │                                      │
   └──► check_weather_window() ──► GO/NO-GO + limiting factors
                                          │
                                          ▼
                              LLM synthesizes final answer
                                          │
                                          ▼
                              Streamlit streams trace + answer
```

The ReAct (Reasoning + Acting) loop continues until the LLM determines it has enough information to answer, or a maximum step limit is reached.

---

## Logs & Troubleshooting

```bash
tail -f /tmp/demo4.log

# Verify nemotron-mini is available
ollama list | grep nemotron

# Test the model directly
ollama run nemotron-mini "What is 2+2?"
```
