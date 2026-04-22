# Demo 1 — Open WebUI Chat Interface

**Port:** 3000  
**Model:** llama3.1:8b-instruct-q4_K_M (default) · llama3.3:70b-instruct-q4_K_M (when available)  
**Hardware:** NVIDIA GB10 Grace Blackwell · CUDA 13.0 · aarch64  
**Network:** Fully air-gapped after setup

---

## What It Is

Open WebUI is a ChatGPT-style browser interface connected to a local Ollama backend. No data leaves the machine. All inference runs on the GB10 GPU.

---

## Starting the Demo

```bash
cd ~/gb10-demos
./start_demos.sh
```

Then open a browser and go to: **http://localhost:3000**

To start Open WebUI manually:
```bash
source ~/gb10-demos/.venv/bin/activate
OLLAMA_BASE_URL=http://localhost:11434 \
  open-webui serve --port 3000
```

---

## First-Time Setup (one time only)

1. Navigate to http://localhost:3000
2. Click **Get Started** and create a local admin account
   - Name, email, and password are stored locally — no internet account needed
3. You will land on the main chat screen

---

## Using the Interface

### Selecting a Model
- Click the model name dropdown at the top center of the chat window
- Available models are pulled automatically from Ollama
- For the expo: start with **llama3.1:8b** for fast responses; switch to **llama3.3:70b** for deeper reasoning (slower first response)

### Basic Chat
1. Type a message in the input box at the bottom
2. Press **Enter** or click the send button
3. The model streams a response token by token

### Useful Features for the Demo
| Feature | How to Access |
|---|---|
| System prompt | Click the settings icon (⚙️) next to the model selector |
| New conversation | Click the pencil icon in the top-left sidebar |
| Conversation history | Left sidebar — all sessions persist locally |
| Regenerate response | Hover over a response → click the refresh icon |
| Copy response | Hover over a response → click the copy icon |

### Suggested Demo Prompts
```
You are a naval warfare analyst. Summarize the key tactical 
considerations for littoral combat operations in contested waters.
```
```
Compare the ISR capabilities of the P-8 Poseidon and the MQ-4C Triton. 
What scenarios favor each platform?
```
```
Draft a FRAGORD for a multi-domain exercise involving surface, 
subsurface, and aviation assets operating in a GPS-denied environment.
```

---

## Switching Models Mid-Demo

1. Click the model dropdown at the top
2. Select the new model — the current conversation carries over
3. The model loads on first use (a few seconds for 8B, ~15s for 70B)

---

## Logs & Troubleshooting

```bash
# View live logs
tail -f /tmp/openwebui.log

# Check Ollama is serving
curl http://localhost:11434/api/tags

# Restart Ollama if needed
pkill ollama && OLLAMA_HOST=0.0.0.0 ollama serve &
```

---

## Hot-Swapping to 70B

Once `llama3.3:70b-instruct-q4_K_M` finishes pulling, it appears automatically in the model dropdown. No restart needed.

```bash
# Check pull progress
tail -f /tmp/pull_70b.log

# Or
ollama list
```
