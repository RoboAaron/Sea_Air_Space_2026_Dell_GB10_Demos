#!/usr/bin/env bash
# Sea-Air-Space 2026 — Demo launcher
# Starts Ollama (if not running), Open WebUI (Demo 1), and both Streamlit apps

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ── Ollama ──────────────────────────────────────────────────────────────────
if ! curl -sf http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "[*] Starting Ollama..."
    OLLAMA_HOST=0.0.0.0 ollama serve > /tmp/ollama.log 2>&1 &
    sleep 4
fi
echo "[✓] Ollama ready"

# ── Python venv ─────────────────────────────────────────────────────────────
source "$SCRIPT_DIR/.venv/bin/activate"

# ── Demo 1: Open WebUI ──────────────────────────────────────────────────────
if ! pgrep -f "open-webui" > /dev/null 2>&1; then
    OWUI="$SCRIPT_DIR/.venv/bin/open-webui"
    if [[ -x "$OWUI" ]]; then
        echo "[*] Starting Open WebUI on port 3000..."
        OLLAMA_BASE_URL=http://localhost:11434 \
        "$OWUI" serve --port 3000 > /tmp/openwebui.log 2>&1 &
        echo "[✓] Open WebUI → http://localhost:3000"
    else
        echo "[!] open-webui not found in venv — run: source .venv/bin/activate && pip install open-webui"
    fi
else
    echo "[✓] Open WebUI already running → http://localhost:3000"
fi

# ── Mission Planning API (port 8504, NemoClaw-callable) ─────────────────────
echo "[*] Starting Mission Planning API on port 8504..."
python "$SCRIPT_DIR/mission_api.py" > /tmp/mission_api.log 2>&1 &
echo "[✓] Mission API → http://localhost:8504/docs"

# ── Demo 2: RAG ─────────────────────────────────────────────────────────────
echo "[*] Starting Demo 2 (RAG) on port 8501..."
streamlit run "$SCRIPT_DIR/demo2_rag.py" \
    --server.port 8501 \
    --server.address 0.0.0.0 \
    --server.headless true \
    --browser.gatherUsageStats false \
    > /tmp/demo2.log 2>&1 &
echo "[✓] Demo 2 → http://localhost:8501"

# ── Demo 3: Vision ──────────────────────────────────────────────────────────
echo "[*] Starting Demo 3 (Vision) on port 8502..."
streamlit run "$SCRIPT_DIR/demo3_vision.py" \
    --server.port 8502 \
    --server.address 0.0.0.0 \
    --server.headless true \
    --browser.gatherUsageStats false \
    > /tmp/demo3.log 2>&1 &
echo "[✓] Demo 3 → http://localhost:8502"

# ── Demo 4: Mission Planning Toolkit ────────────────────────────────────────
echo "[*] Starting Demo 4 (Agent) on port 8503..."
streamlit run "$SCRIPT_DIR/demo4_agent.py" \
    --server.port 8503 \
    --server.address 0.0.0.0 \
    --server.headless true \
    --browser.gatherUsageStats false \
    > /tmp/demo4.log 2>&1 &
echo "[✓] Demo 4 → http://localhost:8503"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " Sea-Air-Space 2026 — Demos Running"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " Demo 1 — Open WebUI Chat  → http://localhost:3000"
echo " Demo 2 — Naval RAG        → http://localhost:8501"
echo " Demo 3 — ISR Vision       → http://localhost:8502"
echo " Demo 4 — Mission Toolkit  → http://localhost:8503"
echo " Mission API (NemoClaw)    → http://localhost:8504/docs"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " Logs: /tmp/ollama.log  /tmp/demo2.log  /tmp/demo3.log  /tmp/demo4.log  /tmp/mission_api.log"
echo ""
wait
