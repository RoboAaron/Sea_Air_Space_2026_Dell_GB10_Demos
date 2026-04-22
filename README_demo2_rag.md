# Demo 2 — Naval Document RAG

**Port:** 8501  
**Embed model:** nomic-embed-text (Nomic AI)  
**Chat model:** llama3.1:8b-instruct-q4_K_M → hot-swap to llama3.3:70b via env var  
**Stack:** Streamlit · LangChain · FAISS · PyPDF  
**Network:** Fully air-gapped after setup

---

## What It Is

A Retrieval-Augmented Generation (RAG) system that lets you ask natural-language questions against a corpus of naval PDF documents. The system:

1. Loads and chunks PDFs into 800-token passages
2. Embeds each chunk with `nomic-embed-text` and stores vectors in a local FAISS index
3. At query time, retrieves the 4 most relevant chunks and passes them to the LLM
4. Returns an answer grounded only in the documents, with source citations

No hallucination from training data — the model can only answer from what's in your documents.

---

## Starting the Demo

```bash
cd ~/gb10-demos
./start_demos.sh
```

Or manually:
```bash
source ~/gb10-demos/.venv/bin/activate
streamlit run ~/gb10-demos/demo2_rag.py \
  --server.port 8501 --server.headless true
```

Navigate to: **http://localhost:8501**

---

## Loading Documents

### Option A — Shared Directory (recommended for expo)
Drop PDF files into:
```
~/gb10-demos/shared_docs/
```
Restart the app and they are indexed automatically on startup. This is the fastest path for a live demo — pre-load all documents before the event.

```bash
cp /path/to/your.pdf ~/gb10-demos/shared_docs/
# Then restart the app
pkill -f "demo2_rag" && ./start_demos.sh
```

### Option B — Live Upload via Sidebar
1. Open the app in the browser
2. In the left sidebar, click **"Or upload additional PDFs"**
3. Select one or more PDF files from your local machine
4. The index builds automatically (progress spinner shown)
5. Uploads are session-scoped — they do not persist across restarts

You can combine both options: shared_docs are always indexed, uploads add to them for the session.

---

## Asking Questions

Type any natural-language question into the chat input at the bottom of the screen.

### Effective Query Patterns

| Goal | Example |
|---|---|
| Specific fact lookup | "What is the maximum operating depth of the Virginia-class submarine?" |
| Cross-document synthesis | "How do the two documents differ on ROE for autonomous systems?" |
| Summary | "Summarize the key points from the logistics section." |
| Procedure lookup | "What are the steps for an emergency jettison of external stores?" |
| Definitions | "Define EMCON and when it is invoked according to these documents." |

### Reading the Response
- The answer appears in the chat panel
- A **Sources:** line below the answer lists which document(s) were used
- If the answer says "I don't know" or "not in the documents" — the information genuinely isn't in the indexed corpus

---

## Hot-Swapping to 70B LLM

The embedding model stays the same — only the answer-generation step changes.

```bash
# Stop the running instance
pkill -f "demo2_rag"

# Restart with 70B
RAG_CHAT_MODEL=llama3.3:70b-instruct-q4_K_M \
  streamlit run ~/gb10-demos/demo2_rag.py \
  --server.port 8501 --server.headless true &
```

The sidebar will reflect the new model name automatically.

---

## Architecture

```
PDF files
   │
   ▼
PyPDFLoader → RecursiveCharacterTextSplitter (800 tok / 100 overlap)
   │
   ▼
nomic-embed-text (Ollama) → FAISS vector index (in-memory + /tmp)
   │
   ▼ (at query time)
User question → embed → top-4 chunk retrieval
   │
   ▼
LLM (llama3.1:8b or 70B) + retrieved context → grounded answer
```

---

## Logs & Troubleshooting

```bash
tail -f /tmp/demo2.log

# Re-index from scratch (clears FAISS cache)
rm -rf /tmp/naval_faiss_index
# Then restart the app
```
