"""Demo 2: RAG over naval PDFs — LangChain + FAISS + nomic-embed-text + llama3.1:8b"""
import os
import hashlib
import tempfile
from pathlib import Path

import streamlit as st
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from langchain_classic.chains import RetrievalQA
from langchain_classic.prompts import PromptTemplate

OLLAMA_BASE  = os.getenv("OLLAMA_HOST", "http://localhost:11434")
EMBED_MODEL  = "nomic-embed-text"
CHAT_MODEL   = os.getenv("RAG_CHAT_MODEL", "llama3.1:8b-instruct-q4_K_M")
SHARED_DOCS  = Path(__file__).parent / "shared_docs"
INDEX_DIR    = "/tmp/naval_faiss_index"

st.set_page_config(page_title="Naval Document RAG", page_icon="⚓", layout="wide")
st.title("⚓ Naval Document RAG — Sea-Air-Space 2026")
st.caption("Air-gapped · Grace Blackwell · nomic-embed-text + llama3.1:8b → hot-swap 70B via RAG_CHAT_MODEL env var")

# ── helpers ──────────────────────────────────────────────────────────────────

def _pdf_digest(paths: list[Path]) -> str:
    h = hashlib.md5()
    for p in sorted(paths):
        h.update(p.name.encode())
        h.update(str(p.stat().st_size).encode())
    return h.hexdigest()

def _load_pdf_bytes(name: str, data: bytes) -> list:
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        f.write(data)
        tmp = f.name
    docs = PyPDFLoader(tmp).load()
    os.unlink(tmp)
    for d in docs:
        d.metadata["source"] = name
    return docs

@st.cache_resource(show_spinner="Building vector index…")
def build_index(digest: str, shared_paths: tuple, upload_names: tuple, upload_data: tuple):
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    all_docs = []
    for p in shared_paths:
        loader = PyPDFLoader(str(p))
        pages  = loader.load()
        for pg in pages:
            pg.metadata["source"] = p.name
        all_docs.extend(pages)
    for name, data in zip(upload_names, upload_data):
        all_docs.extend(_load_pdf_bytes(name, data))
    chunks = splitter.split_documents(all_docs)
    embeddings = OllamaEmbeddings(model=EMBED_MODEL, base_url=OLLAMA_BASE)
    return FAISS.from_documents(chunks, embeddings)

@st.cache_resource(show_spinner=False)
def get_qa(digest: str, shared_paths: tuple, upload_names: tuple, upload_data: tuple):
    vs = build_index(digest, shared_paths, upload_names, upload_data)
    llm = OllamaLLM(model=CHAT_MODEL, base_url=OLLAMA_BASE, temperature=0.1)
    prompt = PromptTemplate(
        input_variables=["context", "question"],
        template=(
            "You are a naval analyst assistant. Use only the provided context.\n\n"
            "Context:\n{context}\n\n"
            "Question: {question}\n\n"
            "Answer concisely and cite the source document when possible:"
        ),
    )
    return RetrievalQA.from_chain_type(
        llm=llm,
        retriever=vs.as_retriever(search_kwargs={"k": 4}),
        chain_type="stuff",
        chain_type_kwargs={"prompt": prompt},
        return_source_documents=True,
    )

# ── sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Document Library")

    shared_pdfs = sorted(SHARED_DOCS.glob("*.pdf")) if SHARED_DOCS.exists() else []
    if shared_pdfs:
        st.success(f"**shared_docs/** — {len(shared_pdfs)} PDF(s) auto-loaded")
        for p in shared_pdfs:
            st.caption(f"• {p.name}")
    else:
        st.info(f"No PDFs in `shared_docs/` yet.\nDrop files in:\n`{SHARED_DOCS}`")

    st.markdown("---")
    uploads = st.file_uploader("Or upload additional PDFs", type="pdf", accept_multiple_files=True)
    st.markdown("---")
    st.markdown(f"**Embed:** `{EMBED_MODEL}`  \n**Chat:** `{CHAT_MODEL}`")

# ── index ────────────────────────────────────────────────────────────────────
upload_names = tuple(u.name for u in uploads)
upload_data  = tuple(u.read() for u in uploads)
digest       = _pdf_digest(shared_pdfs) + str(upload_names)

if not shared_pdfs and not uploads:
    st.info(
        f"No documents loaded yet.\n\n"
        f"• Drop PDFs into `shared_docs/` (auto-indexed on restart)  \n"
        f"• Or upload via the sidebar"
    )
    st.stop()

qa = get_qa(digest, tuple(shared_pdfs), upload_names, upload_data)

# ── chat ─────────────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

query = st.chat_input("Ask a question about the documents…")
if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)
    with st.chat_message("assistant"):
        with st.spinner("Retrieving and generating…"):
            result = qa.invoke({"query": query})
        answer  = result["result"]
        sources = {d.metadata.get("source", "?") for d in result["source_documents"]}
        st.markdown(answer)
        if sources:
            st.caption("Sources: " + ", ".join(sorted(sources)))
        st.session_state.messages.append({"role": "assistant", "content": answer})
