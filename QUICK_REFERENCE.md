# Sea-Air-Space 2026 — Quick Reference Card
*Keep this open during the demo*

---

## URLs

| | |
|--|--|
| Demo 2 — RAG | http://localhost:8501 |
| Demo 3 — Vision | http://localhost:8502 |
| Demo 4 — Mission Toolkit | http://localhost:8503 |
| Mission API docs | http://localhost:8504/docs |

---

## Demo 2 — Best Questions

```
What does NDP 1 say about sea control and the principles of naval warfare?

What is the Navy's current battle force ship count and its 30-year shipbuilding goal?

How does NDP 4 describe sustaining forward-deployed forces?

What are the key advantages and risks of Distributed Maritime Operations?

How do NDP 4 logistics requirements support Distributed Maritime Operations?

Based on all documents, what are the top capability gaps for a Pacific conflict?
```

**More questions (cross-document synthesis):**
```
What does NDP 1 say about command relationships and unity of effort in joint operations?

How does the CRS report describe congressional disagreements over carrier force structure?

According to RAND, what are the primary logistics vulnerabilities in a Western Pacific scenario?

What surface combatant programs does the Navy prioritize toward the 355-ship goal?

How does NDP 1's concept of maritime superiority apply to a multi-domain Pacific conflict?

Compare NDP 4 sustainment doctrine with the logistics shortfalls RAND identifies — where are the gaps?
```

---

## Demo 3 — Steps

1. Pick preset: **Vessel / Maritime ID** or **Airfield Assessment**
2. Click a demo image
3. Click **Analyze**
4. Point out streaming and key findings as they appear

**What each preset looks for:**

| Preset | Model focuses on |
|--------|-----------------|
| Vessel / Maritime ID | Hull type, apparent class, deck config, operational status, wake/heading |
| Airfield Assessment | Runway length/orientation, ramp activity, hardened shelters, fuel infrastructure |
| SAR / Survivor Search | Personnel, rafts, debris fields, vessel distress indicators |
| Damage / BDA | Structural damage extent, before/after indicators, secondary fires |

**While it streams, say:**
- *"It's generating tokens as fast as they're computed — that's local GPU, not a network call."*
- *"Notice it's citing what it can and can't confirm — that's the model being calibrated."*
- *"In an operational chain this output routes directly to the mission planning tools."*

---

## Demo 4 — Mission Planning Toolkit — Best Questions

**Single-tool (fast, clean demo):**
```
F/A-18 emergency in Persian Gulf Sector 3, 4000 lbs remaining.
What are its divert options?

MH-60R has 2800 lbs onboard, bingo is 800 lbs. How long on station?

Generate a MISREP for HAWKEYE 11, P-8 ISR, Arabian Sea,
2026-05-10, 4.5 hrs, no contacts, 12000 lbs fuel on recovery.
```

**Two-tool (shows chained reasoning):**
```
F/A-18 strike: 450nm, 480 kts. Threat assessment for Persian Gulf 2026-07-15.
Can it make the round trip on internal fuel?

MH-60R SAR: 120nm, 130 kts, 500 lbs gear. Arabian Sea weather 2026-06-01.
2800 lbs onboard, 800 bingo — how long on station?

EA-18G Growler: Threat assessment South China Sea 2026-05-15 for EW aircraft.
Is weather GO for flight ops that day?
```

**Three-tool (maximum impact):**
```
Plan a P-8 route: CVN-75 (24.5N 60.2E) → Strait of Hormuz (26.6N 56.3E)
→ NAS Bahrain (26.2N 50.6E) at 340 kts. Feasible? Weather on 2026-06-10?

V-22 CASEVAC: 350nm, 280 kts, 4000 lbs payload. Weather check for amphibious
ops in the Persian Gulf 2026-06-15. Will it make it and where can it divert?

MQ-4C Triton BAMS: Surface threat South China Sea 2026-09-01.
2000 lbs fuel, 600 lbs bingo — how long on station?

F-35C strike: 380nm, 590 kts. Persian Gulf threat 2026-08-20.
If it takes damage with 6000 lbs remaining, what are its divert options?

Generate a MISREP for SHIELD 42, F/A-18 STRIKE, Persian Gulf,
2026-07-15, 2.8 hrs, target destroyed, 2 AIM-7 expended, 3200 lbs on recovery.
```

---

## One-Liners for Skeptics

**No cloud?**
"Zero. Every token generated on this box. Pull the ethernet and it still runs."

**Classified data?**
"Same architecture works in a SCIF — load classified docs, no network path out."

**vs GPT-4?**
"8B model beats cloud latency for short queries. 70B model is on this hardware too — swap with one env var."

**Fine-tuning?**
"GB10 supports full LoRA fine-tuning runs. Bring your corpus, train on-prem, deploy the adapter."

---

## Restart Everything

```bash
cd /home/sea_air_space/gb10-demos && bash start_demos.sh
```

## Check Health

```bash
curl http://localhost:8501/_stcore/health   # Demo 2
curl http://localhost:8502/_stcore/health   # Demo 3
curl http://localhost:8503/_stcore/health   # Demo 4
curl http://localhost:8504/                 # Mission API
```

## Swap to 70B Model (Demo 2)

```bash
RAG_CHAT_MODEL=llama3.3:70b-instruct-q4_K_M \
  streamlit run demo2_rag.py --server.port 8501 --server.headless true
```

---

*PRESENTER_GUIDE.md has full talking points and Q&A handling*
