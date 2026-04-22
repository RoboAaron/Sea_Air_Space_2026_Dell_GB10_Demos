"""Demo 3: ISR Vision Analysis — llama3.2-vision:11b"""
import os, base64, io
import streamlit as st
import requests
from PIL import Image

OLLAMA_BASE = os.getenv("OLLAMA_HOST", "http://localhost:11434")
VISION_MODEL = "llama3.2-vision:11b"

ISR_PRESETS = {
    "General ISR Analysis": (
        "You are an ISR (Intelligence, Surveillance, Reconnaissance) analyst. "
        "Describe everything visible in this image: objects, infrastructure, "
        "activity, and any tactically relevant observations."
    ),
    "Vessel / Maritime ID": (
        "You are a naval intelligence analyst. Identify any vessels, their "
        "approximate class/type, heading, wake patterns, and any notable deck "
        "equipment or markings visible in this image."
    ),
    "Airfield / Runway Assessment": (
        "You are an air intelligence analyst. Identify aircraft types, parking "
        "positions, runway condition, support equipment, and any operational "
        "indicators visible in this image."
    ),
    "Ground Force Activity": (
        "You are a ground intelligence analyst. Describe vehicle types, troop "
        "formations, fortifications, supply lines, or any other ground activity "
        "visible in this image."
    ),
    "Custom prompt": None,
}

st.set_page_config(page_title="ISR Vision Analysis", page_icon="🛰️", layout="wide")
st.title("🛰️ ISR Vision Analysis — Sea-Air-Space 2026")
st.caption("Runs fully air-gapped on Grace Blackwell · llama3.2-vision:11b")

with st.sidebar:
    st.header("Analysis Settings")
    preset = st.selectbox("Analysis type", list(ISR_PRESETS.keys()))
    if preset == "Custom prompt":
        custom = st.text_area("Custom system prompt", height=150)
        system_prompt = custom
    else:
        system_prompt = ISR_PRESETS[preset]
        st.text_area("System prompt (read-only)", value=system_prompt, height=150, disabled=True)
    temperature = st.slider("Temperature", 0.0, 1.0, 0.1, 0.05)
    st.markdown("---")
    st.markdown(f"**Model:** `{VISION_MODEL}`")

col_upload, col_result = st.columns([1, 1])

with col_upload:
    st.subheader("Image Input")
    source = st.radio("Source", ["Upload file", "Paste URL"], horizontal=True)
    img_bytes = None
    if source == "Upload file":
        upload = st.file_uploader("Upload image", type=["jpg","jpeg","png","tif","tiff","bmp"])
        if upload:
            img_bytes = upload.read()
    else:
        url = st.text_input("Image URL")
        if url:
            try:
                r = requests.get(url, timeout=10)
                r.raise_for_status()
                img_bytes = r.content
            except Exception as e:
                st.error(f"Could not fetch image: {e}")

    if img_bytes:
        st.image(img_bytes, caption="Input image", use_container_width=True)

with col_result:
    st.subheader("Analysis")
    analyze = st.button("Analyze Image", type="primary", disabled=(img_bytes is None))

    if analyze and img_bytes:
        b64 = base64.b64encode(img_bytes).decode()
        payload = {
            "model": VISION_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": system_prompt,
                    "images": [b64],
                }
            ],
            "stream": True,
            "options": {"temperature": temperature},
        }
        with st.spinner("Analyzing…"):
            box = st.empty()
            text = ""
            try:
                with requests.post(
                    f"{OLLAMA_BASE}/api/chat",
                    json=payload,
                    stream=True,
                    timeout=120,
                ) as resp:
                    resp.raise_for_status()
                    import json as _json
                    for line in resp.iter_lines():
                        if line:
                            chunk = _json.loads(line)
                            delta = chunk.get("message", {}).get("content", "")
                            text += delta
                            box.markdown(text)
                            if chunk.get("done"):
                                break
            except Exception as e:
                st.error(f"Inference error: {e}")
