# Sea-Air-Space 2026 — AI Demo Presenter Guide
## NVIDIA Grace Blackwell GB10 · Air-Gapped Naval AI Suite

---

## System at a Glance

| Demo | URL | What It Shows |
|------|-----|---------------|
| Demo 2 — Naval RAG | http://localhost:8501 | Ask questions against real naval doctrine PDFs |
| Demo 3 — ISR Vision | http://localhost:8502 | AI analysis of aerial/maritime imagery |
| Demo 4 — Mission Planning Toolkit | http://localhost:8503 | Agent driving 7 mission planning tools |
| Mission API | http://localhost:8504/docs | REST API callable from NemoClaw / external agents |

**All inference runs locally on the GB10. No cloud. No internet required after setup.**

---

## Hardware Talking Points

- **NVIDIA Grace Blackwell GB10** — 1 Petaflop FP8, 128GB unified CPU+GPU memory
- **Unified memory architecture** — LLM weights and embeddings share the same pool; no PCIe bottleneck
- **124GB VRAM** — runs 70B parameter models comfortably; 8B models are near-instant
- **Air-gapped capable** — all models pulled once, then runs fully offline; suitable for classified environments
- **aarch64 / ARM64** — same ISA as carrier-grade edge nodes; deployable forward

---

## Opening Narrative (2 minutes)

> "What you're looking at is a complete naval AI stack running entirely on a single NVIDIA Grace Blackwell module —
> no cloud, no data leaving the ship, no latency to a data center.
>
> We have four capabilities running simultaneously: a document Q&A system trained on actual naval doctrine,
> an ISR image analysis tool, an autonomous mission planning agent that calls its own tools,
> and a REST API that NemoClaw — NVIDIA's agentic framework — can call directly.
>
> Every answer you'll see comes from local inference. The model never phones home."

---

## Demo Flow (recommended order)

### 1. Start with Demo 2 — Naval RAG (http://localhost:8501)
*Establishes credibility: AI answering from real documents, not hallucinating.*

**Opening line:**
> "This is retrieval-augmented generation. The model has read five naval publications —
> NDP 1, NDP 4, a CRS force structure report, and two RAND studies.
> Watch it answer from the actual text."

**Questions to ask (in order):**
1. `What does NDP 1 say about sea control and the principles of naval warfare?`
   - *Expected: cites NDP 1 doctrine on control of sea lines of communication, decisive operations*
2. `What is the Navy's current battle force ship count and its 30-year shipbuilding goal?`
   - *Expected: 296 ships, 355-ship goal by FY2038*
3. `How do the logistics requirements in NDP 4 support Distributed Maritime Operations?`
   - *Best cross-document question — shows synthesis, not just lookup*

**Audience hook:** Ask an attendee to submit their own question. The system handles anything in the documents.

---

### 2. Move to Demo 3 — ISR Vision (http://localhost:8502)
*Visual impact — audience immediately understands what AI is doing.*

**Opening line:**
> "Same hardware, different capability. This is a vision-language model analyzing aerial imagery —
> the kind of thing that would normally run in a data center. It's running here, on one module."

**Steps:**
1. Select a preset from the left sidebar — **"Vessel / Maritime ID"** or **"Airfield Assessment"** works best
2. Click one of the pre-loaded demo images (carrier overhead, NAS aerial, etc.)
3. Click **Analyze**
4. Point out that the model is streaming its reasoning in real time

**Talking points while it streams:**
- "Notice it's streaming — the model generates tokens as fast as they're computed"
- "It's identifying vessel class, deck configuration, apparent operational status"
- "In an operational context this gets chained — image comes in, analysis goes out to the mission planner"

**If asked about accuracy:** "This is a commercial 11B parameter model. An operational system would use a domain-fine-tuned model on classified imagery datasets — this demonstrates the architecture and latency profile."

---

### 3. Finish with Demo 4 — Mission Planning Toolkit (http://localhost:8503)
*The payoff — a ReAct agent driving seven naval planning tools.*

**Opening line:**
> "Now we tie it together. This is a suite of mission planning tools — fuel burn, weather, threat assessment,
> route planning, time-on-station, divert fields, and MISREP generation — driven by a LangGraph ReAct agent.
> It decides which tools to call, calls them, reads the results, and reasons toward an answer."

**Questions to ask (pick 2):**
1. `F/A-18 strike package: 450nm, 480 kts. What's the threat environment in the Persian Gulf on 2026-07-15, and can it make the round trip on internal fuel?`
   - *Will call: assess_threat_environment + calculate_fuel_burn*

2. `MH-60R SAR mission: 120nm from the carrier, 130 kts, 500 lbs of gear. Weather check for the Arabian Sea on 2026-06-01, and how long can it stay on station with 2800 lbs onboard and 800 bingo?`
   - *Will call: calculate_fuel_burn + check_weather_window + calculate_time_on_station*

3. `F/A-18 declares emergency in Persian Gulf Sector 3, 4000 lbs fuel remaining. What are its divert options?`
   - *Single-tool, fast, dramatic response*

4. `Generate a MISREP for HAWKEYE 11, P-8 ISR mission in the Arabian Sea, 2026-05-10, 4.5 hours duration, no contacts found, 12000 lbs fuel on recovery.`
   - *Produces structured military report — good closer*

**Point out the reasoning trace** (expandable panel above the answer):
> "See this trace? Every tool call, every argument, every result — logged. Full auditability.
> In a program-of-record system this feeds the mission debrief automatically."

---

### 4. Bonus — Mission API / NemoClaw (http://localhost:8504/docs)
*For technical audiences or if NemoClaw is running.*

**Opening line:**
> "Every tool the agent just used is also exposed as a REST API.
> NemoClaw — NVIDIA's agentic orchestration framework — calls these endpoints from inside its sandbox.
> One API, two consumers: the Streamlit agent and the NemoClaw workflow."

Show the `/docs` Swagger UI. Click **Try it out** on `/tools/threat-assessment` and run a live call.

---

## Handling Tough Questions

**"Could this run on a ship / in a SCIF?"**
> "The architecture is designed for exactly that. Air-gapped, no external dependencies after initial setup.
> The GB10 form factor fits in a 1U-equivalent enclosure. The models are US-origin — Meta Llama, Nomic AI."

**"What about classified data?"**
> "This demo runs on unclassified open-source documents. The architecture is the same for classified —
> you'd stand this up in the appropriate enclave, load classified corpora, and the model never exfiltrates data
> because there's no network path out."

**"How does this compare to GPT-4 / cloud AI?"**
> "Latency-wise, the 8B model is faster than a cloud round-trip for short queries.
> The 70B model on this hardware is competitive with GPT-3.5-class accuracy.
> The key difference is sovereignty — you own the inference, the data never leaves."

**"Can you fine-tune on our data?"**
> "Yes. The GB10 supports full fine-tuning runs. You'd bring your domain corpus,
> run a LoRA fine-tune, and deploy the adapter — all on-prem."

**"Is the data actually in the model or just retrieved?"**
> "Great question — in Demo 2 it's retrieved, not baked in. The documents are chunked, embedded into a
> vector store, and the relevant passages are passed to the model at query time.
> That means you can update the document set without retraining."

---

## Common Issues & Quick Fixes

| Symptom | Fix |
|---------|-----|
| Demo 2 gives "no context" answers | Index may need rebuild — refresh the page, it rebuilds on first query |
| Demo 3 inference is slow (>60s) | Normal for first call — model loads into memory; subsequent calls are faster |
| Demo 4 agent doesn't call tools | Rare — try rephrasing with explicit numbers ("450nm", "480 kts") |
| Demo 4 agent loops without answering | Click "Clear conversation" in sidebar, retry |
| Any demo page won't load | Run: `curl http://localhost:850X/_stcore/health` to verify process is alive |
| API returns 422 | Check JSON — all required fields must be present (see `/docs` for schema) |

**Restart all demos:**
```bash
cd /home/sea_air_space/gb10-demos
bash start_demos.sh
```

---

## Model Reference

| Model | Size | Used By | Loaded |
|-------|------|---------|--------|
| llama3.1:8b-instruct-q4_K_M | ~5GB | Demo 2 RAG, Demo 4 Agent | Yes |
| llama3.2-vision:11b | ~8GB | Demo 3 Vision | Yes |
| llama3.3:70b-instruct-q4_K_M | ~43GB | Demo 2 (swap via env var) | Yes |
| nomic-embed-text | ~274MB | Demo 2 embeddings | Yes |

**Swap Demo 2 to 70B for deeper answers:**
```bash
RAG_CHAT_MODEL=llama3.3:70b-instruct-q4_K_M streamlit run demo2_rag.py --server.port 8501
```

---

*Sea-Air-Space 2026 · NVIDIA Grace Blackwell GB10 · All inference air-gapped and on-device*
