# Demo 3 — ISR Vision Analysis

**Port:** 8502  
**Model:** llama3.2-vision:11b (Meta)  
**Stack:** Streamlit · Pillow · Ollama multimodal API  
**Network:** Fully air-gapped after setup

---

## What It Is

An Intelligence, Surveillance, and Reconnaissance (ISR) image analysis tool powered by a local multimodal vision-language model. Upload any imagery — satellite, aerial, EO/IR — and receive a structured analyst-style report without sending data off-device.

The model accepts an image and a system prompt, then streams an analysis response. Four preset analyst personas are included, plus a free-text custom prompt mode.

---

## Starting the Demo

```bash
cd ~/gb10-demos
./start_demos.sh
```

Or manually:
```bash
source ~/gb10-demos/.venv/bin/activate
streamlit run ~/gb10-demos/demo3_vision.py \
  --server.port 8502 --server.headless true
```

Navigate to: **http://localhost:8502**

---

## Interface Layout

The screen is split into two columns:

| Left — Image Input | Right — Analysis Output |
|---|---|
| Source selector (upload or URL) | Analysis type selector (sidebar) |
| Image preview | Streaming model response |
| Analyze button | |

---

## Analysis Presets

Select the analysis type in the **left sidebar** before clicking Analyze.

### General ISR Analysis
Broad scene description: objects, infrastructure, activity, and any tactically relevant observations. Use this as a starting point for unfamiliar imagery.

### Vessel / Maritime ID
Focused on naval intelligence: vessel class/type, heading, wake patterns, deck equipment, and markings. Best used with overhead maritime imagery.

### Airfield / Runway Assessment
Aircraft type identification, parking positions, runway condition, support equipment, and operational indicators. Use with airfield overhead imagery.

### Ground Force Activity
Vehicle types, troop formations, fortifications, supply lines, and other ground activity indicators. Use with land imagery showing military activity.

### Custom Prompt
Write your own system prompt for specialized analysis tasks — CBRN screening, infrastructure assessment, route analysis, etc.

---

## Loading an Image

### Upload a File
1. Select **"Upload file"** radio button
2. Click the file uploader and select a JPG, PNG, TIF, BMP, or JPEG image
3. A preview appears immediately in the left column

### Paste a URL
1. Select **"Paste URL"** radio button
2. Paste a direct image URL into the text field
3. The image is fetched and previewed (requires network access to the URL host)

---

## Running an Analysis

1. Load an image (upload or URL)
2. Select the appropriate analysis preset in the sidebar
3. Adjust **Temperature** (sidebar slider):
   - `0.0–0.1` — precise, conservative, repeatable
   - `0.3–0.5` — more interpretive, surfaces possibilities
4. Click **Analyze Image**
5. The response streams into the right column in real time

---

## Demo Flow for the Expo

**Recommended sequence:**

1. Open app at http://localhost:8502
2. Set analysis type to **Vessel / Maritime ID**
3. Upload a ship overhead image
4. Click Analyze — let the stream run live for the audience
5. Switch to **Airfield / Runway Assessment**, load a different image
6. Demonstrate **Custom Prompt** with a prompt the audience suggests

**Tips:**
- Pre-load 3–4 images before the presentation so there's no file-browsing delay
- Keep temperature at `0.1` for consistent, professional-sounding output
- The model streams token by token — the live streaming effect is itself a strong visual

---

## Image Sourcing Notes

For air-gapped operation, stage all demo images locally before the event. Acceptable sources for pre-staged images:
- Unclassified imagery from USGS EarthExplorer
- Google Earth historical imagery (screenshot/export)
- Public domain satellite imagery (Copernicus/Sentinel via web download)
- Exercise photography

Do not use images containing classified or CUI content on this system without appropriate accreditation.

---

## Logs & Troubleshooting

```bash
tail -f /tmp/demo3.log

# Test the vision model directly
ollama run llama3.2-vision:11b "Describe this image" --image /path/to/image.jpg

# Check model is loaded
ollama list | grep vision
```
