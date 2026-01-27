import streamlit as st
import requests
import json
import os
from datetime import datetime

FASTAPI_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8001/run-ocr")

# ---------------------------
# ✅ PAGE CONFIG
# ---------------------------
st.set_page_config(
    page_title="AI Document Extractor",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------
# ✅ PREMIUM UI CSS (Space Grotesk + NO icon distortion)
# ---------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&display=swap');

    /* ✅ Apply Space Grotesk ONLY to normal text elements */
    html, body, .stApp, p, label, input, textarea, button, h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: 0.15px !important;
    }

    /* ✅ FIX: Keep Streamlit Material icons working */
    .material-icons,
    .material-symbols-outlined,
    .material-symbols-rounded,
    .material-symbols-sharp,
    [class*="material-icons"],
    [class*="material-symbols"] {
        font-family: "Material Icons" !important;
        letter-spacing: normal !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 10% 10%, rgba(157,78,255,0.35) 0%, rgba(0,0,0,0) 40%),
            radial-gradient(circle at 90% 15%, rgba(0,224,255,0.25) 0%, rgba(0,0,0,0) 45%),
            radial-gradient(circle at 60% 90%, rgba(255,211,106,0.18) 0%, rgba(0,0,0,0) 55%),
            linear-gradient(180deg, #05010F 0%, #060A1A 50%, #050610 100%);
        color: #FFFFFF;
    }

    footer {visibility: hidden;}
    /* ✅ don't hide header (sidebar toggle icon lives there) */

    /* ✅ Hero */
    .hero {
        padding: 28px 28px 22px 28px;
        border-radius: 26px;
        background: linear-gradient(145deg, rgba(255,255,255,0.07), rgba(255,255,255,0.02));
        border: 1px solid rgba(255,255,255,0.12);
        box-shadow: 0 25px 80px rgba(0,0,0,0.45);
        position: relative;
        overflow: hidden;
        margin-bottom: 18px;
    }

    .hero:before {
        content: "";
        position: absolute;
        inset: -80px;
        background:
            radial-gradient(circle at 30% 20%, rgba(0,224,255,0.18), transparent 55%),
            radial-gradient(circle at 70% 80%, rgba(157,78,255,0.22), transparent 55%);
        filter: blur(40px);
        opacity: 0.85;
        pointer-events: none;
    }

    .hero h1 {
        font-size: 2.25rem;
        margin: 0;
        line-height: 1.18;
        font-weight: 800;
        background: linear-gradient(90deg, #9D4EFF, #00E0FF, #FFD36A);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: 0.6px;
        position: relative;
        z-index: 2;
    }

    .hero p {
        margin: 10px 0 0 0;
        color: rgba(255,255,255,0.82);
        font-size: 1.02rem;
        position: relative;
        z-index: 2;
    }

    /* ✅ Cards */
    .card {
        padding: 18px;
        border-radius: 22px;
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.12);
        box-shadow: 0 18px 60px rgba(0,0,0,0.38);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
        position: relative;
        overflow: hidden;
    }

    .card:hover {
        transform: translateY(-3px);
        box-shadow: 0 22px 75px rgba(0,0,0,0.48);
    }

    /* ✅ Metric cards */
    .metric-card {
        padding: 16px;
        border-radius: 18px;
        background: linear-gradient(160deg, rgba(0,224,255,0.10), rgba(157,78,255,0.10));
        border: 1px solid rgba(255,255,255,0.12);
        box-shadow: 0 14px 55px rgba(0,0,0,0.35);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        transition: transform 0.16s ease;
    }

    .metric-card:hover {
        transform: translateY(-2px);
    }

    .label {
        font-size: 0.85rem;
        opacity: 0.74;
        font-weight: 600;
    }

    .value {
        font-size: 1.1rem;
        font-weight: 800;
        margin-top: 4px;
        color: rgba(255,255,255,0.95);
        word-break: break-word;
    }

    /* ✅ Buttons (global) */
    .stButton > button {
        width: 100%;
        border-radius: 16px !important;
        padding: 0.75rem 1.1rem !important;
        font-weight: 900 !important;
        border: 1px solid rgba(255,255,255,0.10) !important;
        background: linear-gradient(90deg, rgba(157,78,255,0.95), rgba(0,224,255,0.95)) !important;
        color: #061018 !important;
        box-shadow: 0 18px 55px rgba(0,224,255,0.18), 0 18px 55px rgba(157,78,255,0.14) !important;
        transition: transform 0.14s ease-in-out, box-shadow 0.14s ease-in-out !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) scale(1.01);
        box-shadow: 0 22px 65px rgba(0,224,255,0.22), 0 22px 65px rgba(157,78,255,0.18) !important;
    }

    /* ✅ Inputs */
    .stTextInput input, .stNumberInput input, .stTextArea textarea {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
        border-radius: 14px !important;
        color: rgba(255,255,255,0.92) !important;
    }

    /* ✅ File uploader */
    [data-testid="stFileUploader"] {
        border-radius: 18px !important;
        border: 1px dashed rgba(255,255,255,0.20) !important;
        background: rgba(255,255,255,0.04) !important;
        padding: 14px !important;
    }

    /* ✅ Expander */
    details {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.10) !important;
        border-radius: 16px !important;
        padding: 8px 12px !important;
        box-shadow: 0 12px 35px rgba(0,0,0,0.35);
    }

    /* ✅ Tabs */
    div[data-baseweb="tab-list"] { gap: 10px; }

    button[data-baseweb="tab"] {
        border-radius: 14px !important;
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        color: rgba(255,255,255,0.88) !important;
        padding: 10px 14px !important;
        font-weight: 800 !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(90deg, rgba(157,78,255,0.40), rgba(0,224,255,0.35)) !important;
        border: 1px solid rgba(0,224,255,0.28) !important;
        color: #FFFFFF !important;
    }

    /* ✅ Loader */
    .loader-wrap {
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 14px 16px;
        border-radius: 18px;
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.10);
        box-shadow: 0 14px 45px rgba(0,0,0,0.35);
        backdrop-filter: blur(12px);
    }

    .loader {
        width: 22px;
        height: 22px;
        border-radius: 50%;
        border: 3px solid rgba(255,255,255,0.25);
        border-top: 3px solid #00E0FF;
        animation: spin 0.9s linear infinite;
    }

    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }

    .loader-text {
        font-weight: 800;
        color: rgba(255,255,255,0.92);
    }

    /* ✅ Progress glow */
    div[role="progressbar"] > div {
        background: linear-gradient(90deg, #9D4EFF, #00E0FF, #FFD36A) !important;
        box-shadow: 0 0 18px rgba(0,224,255,0.25) !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------------------
# ✅ HERO SECTION
# ---------------------------
st.markdown(
    """
    <div class="hero">
        <h1>✨ AI Document Extractor</h1>
        <p>
            Upload a PDF and instantly get clean, structured insights — perfect for non-technical users,
            with JSON available for technical teams.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ---------------------------
# ✅ SIDEBAR
# ---------------------------
with st.sidebar:
    st.markdown("## ⚙️ Extraction Settings")
    st.caption("These settings affect the demo experience only.")

    max_pages = st.slider("Max pages to process", min_value=1, max_value=20, value=5, step=1)
    show_raw_json = st.toggle("Show raw JSON output", value=True)
    show_tables = st.toggle("Show tables in viewer", value=True)
    show_form_fields = st.toggle("Show form fields in viewer", value=True)
    show_signatures = st.toggle("Show signatures in viewer", value=True)

    st.markdown("---")
    st.markdown("## ✅ Backend Status")

    try:
        ping = requests.get("http://127.0.0.1:8001/", timeout=2)
        if ping.status_code == 200:
            st.success("FastAPI is running ✅")
        else:
            st.warning("FastAPI is not responding correctly")
    except:
        st.error("FastAPI is OFF ❌\n\nRun backend:\n`uvicorn main:app --reload --port 8001`")

# ---------------------------
# ✅ MAIN UI
# ---------------------------
left, right = st.columns([1.25, 0.75], gap="large")

with left:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("📄 Upload your PDF")
    uploaded = st.file_uploader("Choose a PDF file", type=["pdf"], label_visibility="collapsed")

    if uploaded:
        st.success(f"✅ File ready: **{uploaded.name}**")
        st.caption(f"Uploaded at: {datetime.now().strftime('%d %b %Y, %I:%M %p')}")
    else:
        st.info("Upload a PDF to begin extraction.")

    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🚀 Run Extraction")
    st.caption("One-click extraction with premium client-friendly output.")
    run_btn = st.button("✨ Start Extraction", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------
# ✅ EXTRACTION
# ---------------------------
if "result" not in st.session_state:
    st.session_state.result = None

def show_loader(container, msg: str):
    container.markdown(
        f"""
        <div class="loader-wrap">
            <div class="loader"></div>
            <div class="loader-text">{msg}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

if run_btn:
    if not uploaded:
        st.warning("Please upload a PDF first ✅")
    else:
        st.session_state.result = None
        status = st.empty()
        progress = st.progress(0)

        try:
            show_loader(status, "Uploading document to extraction engine…")
            progress.progress(20)

            files = {"file": (uploaded.name, uploaded.getvalue(), "application/pdf")}

            show_loader(status, "Running AI extraction… please wait ✨")
            progress.progress(55)

            res = requests.post(FASTAPI_URL, files=files, timeout=600)

            progress.progress(85)

            if res.status_code != 200:
                status.error("Extraction failed ❌")
                st.code(res.text)
            else:
                data = res.json()
                if isinstance(data, dict) and data.get("status") == "error":
                    status.error("Backend returned an error ❌")
                    st.json(data)
                else:
                    st.session_state.result = data
                    status.success("✅ Extraction completed successfully!")
                    progress.progress(100)

        except Exception as e:
            status.error("Something went wrong ❌")
            st.error(str(e))

# ---------------------------
# ✅ RESULTS VIEW
# ---------------------------
result = st.session_state.result

if result:
    st.markdown("## ✅ Extracted Output")

    doc = result.get("document", {})
    pages = result.get("pages", [])

    c1, c2, c3, c4 = st.columns(4, gap="large")
    with c1:
        st.markdown(
            f"<div class='metric-card'><div class='label'>File Name</div><div class='value'>{doc.get('file_name','—')}</div></div>",
            unsafe_allow_html=True
        )
    with c2:
        st.markdown(
            f"<div class='metric-card'><div class='label'>Document Type</div><div class='value'>{doc.get('document_type','—')}</div></div>",
            unsafe_allow_html=True
        )
    with c3:
        st.markdown(
            f"<div class='metric-card'><div class='label'>Pages Extracted</div><div class='value'>{doc.get('total_pages',len(pages))}</div></div>",
            unsafe_allow_html=True
        )
    with c4:
        extracted_at = (doc.get("extracted_at", "")[:19].replace("T", " ")) if doc.get("extracted_at") else "—"
        st.markdown(
            f"<div class='metric-card'><div class='label'>Extracted At</div><div class='value'>{extracted_at}</div></div>",
            unsafe_allow_html=True
        )

    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["💛 Client View", "🧾 Raw JSON", "⬇️ Export"])

    # ---------------------------
    # 💛 CLIENT VIEW
    # ---------------------------
    with tab1:
        st.subheader("💛 Client-Friendly View")
        st.caption("This view is for non-technical users. Easy to read ✅")

        for p in pages:
            page_no = p.get("page", "—")
            section = p.get("section", "UNKNOWN")

            with st.expander(f"📄 Page {page_no} — {section}", expanded=False):

                if show_form_fields and "form_fields" in p and isinstance(p["form_fields"], dict):
                    st.markdown("### 📝 Key Details Found")
                    rows = [{"Field": k.replace("_", " ").title(), "Value": v} for k, v in p["form_fields"].items()]
                    st.dataframe(rows, use_container_width=True, hide_index=True)
                else:
                    st.info("No form fields extracted on this page.")

                if show_tables and "tables" in p and isinstance(p["tables"], dict):
                    st.markdown("### 📊 Tables")
                    for tname, tdata in p["tables"].items():
                        st.markdown(f"**{tname}**")
                        if isinstance(tdata, list) and len(tdata) > 0:
                            st.dataframe(tdata, use_container_width=True)
                        else:
                            st.info("No rows found.")

                if show_signatures and "signatures" in p:
                    st.markdown("### ✍️ Signatures")
                    st.json(p["signatures"])

                if "error_message" in p:
                    st.error(p["error_message"])

    # ---------------------------
    # 🧾 RAW JSON
    # ---------------------------
    with tab2:
        st.subheader("🧾 Raw JSON Output (Technical View)")
        if show_raw_json:
            st.json(result)
        else:
            st.info("Raw JSON view disabled in sidebar settings.")

    # ---------------------------
    # ⬇️ EXPORT
    # ---------------------------
    with tab3:
        st.subheader("⬇️ Export Results")

        json_text = json.dumps(result, indent=2, ensure_ascii=False)

        st.download_button(
            "⬇️ Download JSON",
            data=json_text,
            file_name="structured_output.json",
            mime="application/json",
            use_container_width=True
        )

        st.caption("You can also copy the JSON below:")
        st.text_area("Copy JSON", value=json_text, height=220)
