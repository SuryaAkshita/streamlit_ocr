import streamlit as st
import requests
import json
from datetime import datetime

FASTAPI_URL = "http://127.0.0.1:8001/run-ocr"

# ---------------------------
# ✅ PAGE CONFIG
# ---------------------------
st.set_page_config(
    page_title="AI Document Extractor",
    page_icon="✨",
    layout="wide"
)

# ---------------------------
# ✅ PREMIUM UI CSS
# ---------------------------
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top left, #0B1B3A 0%, #050A14 45%, #000000 100%);
        color: #FFFFFF;
    }

    /* Hide Streamlit footer */
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .hero {
        padding: 28px 28px 20px 28px;
        border-radius: 22px;
        background: linear-gradient(135deg, rgba(255,215,0,0.14), rgba(255,255,255,0.03));
        border: 1px solid rgba(255,215,0,0.22);
        box-shadow: 0 20px 60px rgba(0,0,0,0.45);
        margin-bottom: 18px;
    }

    .hero h1 {
        font-size: 2.1rem;
        margin: 0;
        line-height: 1.15;
        color: #FFD700;
        letter-spacing: 0.4px;
    }

    .hero p {
        margin: 10px 0 0 0;
        color: rgba(255,255,255,0.85);
        font-size: 1.02rem;
    }

    .card {
        padding: 18px;
        border-radius: 18px;
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.10);
        box-shadow: 0 12px 35px rgba(0,0,0,0.35);
    }

    .metric-card {
        padding: 16px;
        border-radius: 16px;
        background: rgba(255,215,0,0.07);
        border: 1px solid rgba(255,215,0,0.20);
        box-shadow: 0 12px 35px rgba(0,0,0,0.30);
    }

    .label {
        font-size: 0.85rem;
        opacity: 0.75;
    }

    .value {
        font-size: 1.15rem;
        font-weight: 700;
        margin-top: 3px;
        color: #FFFFFF;
    }

    .gold-btn button {
        background: linear-gradient(135deg, #FFD700, #F5C542) !important;
        color: #0A1633 !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 0.7rem 1.1rem !important;
        font-weight: 800 !important;
        box-shadow: 0 12px 35px rgba(255,215,0,0.20) !important;
        transition: transform 0.12s ease-in-out;
    }

    .gold-btn button:hover {
        transform: translateY(-2px);
    }

    .soft-btn button {
        border-radius: 14px !important;
        padding: 0.65rem 1rem !important;
        font-weight: 700 !important;
    }

    .small-note {
        font-size: 0.88rem;
        opacity: 0.78;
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
            Upload a document and instantly get clean, structured, client-ready JSON output —
            including sections, form fields, tables, and signature details.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ---------------------------
# ✅ SIDEBAR: SETTINGS
# ---------------------------
with st.sidebar:
    st.markdown("## ⚙️ Extraction Settings")
    st.markdown("<div class='small-note'>These settings affect the demo experience only.</div>", unsafe_allow_html=True)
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
        st.error("FastAPI is OFF ❌\n\nRun backend first:\n`uvicorn main:app --reload --port 8001`")

# ---------------------------
# ✅ MAIN UPLOAD AREA
# ---------------------------
left, right = st.columns([1.2, 0.8], gap="large")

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
    st.caption("One-click extraction. Clean output. Client-friendly view.")

    run_btn = st.button("✨ Start Extraction", use_container_width=True, type="primary")
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------
# ✅ EXTRACTION LOGIC
# ---------------------------
if "result" not in st.session_state:
    st.session_state.result = None

if run_btn:
    if not uploaded:
        st.warning("Please upload a PDF first ✅")
    else:
        st.session_state.result = None

        # Pretty progress
        progress = st.progress(0)
        status = st.empty()

        try:
            status.info("Uploading document to extraction engine...")
            progress.progress(15)

            files = {"file": (uploaded.name, uploaded.getvalue(), "application/pdf")}

            status.info("Running AI extraction... (this can take a few seconds)")
            progress.progress(45)

            res = requests.post(FASTAPI_URL, files=files, timeout=600)

            progress.progress(75)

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
                    status.success("Extraction completed successfully ✅")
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

    # Summary strip
    doc = result.get("document", {})
    pages = result.get("pages", [])

    c1, c2, c3, c4 = st.columns(4, gap="large")
    with c1:
        st.markdown("<div class='metric-card'><div class='label'>File Name</div><div class='value'>{}</div></div>".format(
            doc.get("file_name", "—")
        ), unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='metric-card'><div class='label'>Document Type</div><div class='value'>{}</div></div>".format(
            doc.get("document_type", "—")
        ), unsafe_allow_html=True)
    with c3:
        st.markdown("<div class='metric-card'><div class='label'>Pages Extracted</div><div class='value'>{}</div></div>".format(
            doc.get("total_pages", len(pages))
        ), unsafe_allow_html=True)
    with c4:
        st.markdown("<div class='metric-card'><div class='label'>Extracted At</div><div class='value'>{}</div></div>".format(
            (doc.get("extracted_at", "")[:19].replace("T", " ")) if doc.get("extracted_at") else "—"
        ), unsafe_allow_html=True)

    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["📌 Client View", "🧾 Raw JSON", "⬇️ Export"])

    # ---------------------------
    # 📌 CLIENT VIEW
    # ---------------------------
    with tab1:
        st.subheader("📌 Extracted Details (Easy View)")

        for p in pages:
            page_no = p.get("page", "—")
            section = p.get("section", "UNKNOWN")

            with st.expander(f"📄 Page {page_no} — {section}", expanded=False):

                # Form fields
                if show_form_fields and "form_fields" in p:
                    st.markdown("### 📝 Form Fields")
                    st.json(p["form_fields"])

                # Tables
                if show_tables and "tables" in p:
                    st.markdown("### 📊 Tables")
                    tables = p["tables"]
                    if isinstance(tables, dict):
                        for tname, tdata in tables.items():
                            st.markdown(f"**{tname}**")
                            if isinstance(tdata, list) and len(tdata) > 0:
                                st.dataframe(tdata, use_container_width=True)
                            else:
                                st.info("No rows found.")

                # Signatures
                if show_signatures and "signatures" in p:
                    st.markdown("### ✍️ Signatures")
                    st.json(p["signatures"])

                # Errors
                if "error_message" in p:
                    st.error(p["error_message"])

    # ---------------------------
    # 🧾 RAW JSON
    # ---------------------------
    with tab2:
        st.subheader("🧾 Raw JSON Output")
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