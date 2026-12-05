import streamlit as st
import json
from src.pipeline import analyze
from src.pdf_utils import extract_pdf
from src.model_adapter import LocalModel
from src.safety import check_scope

st.set_page_config(page_title="Defence Document Assistant", page_icon="🛡️", layout="wide")
st.title("🛡️ Offline Defence Document Assistant")
st.caption("Local document assistance • context-aware acronym candidates • source-grounded summaries")
st.warning("Prototype for public, unclassified documents only. Never upload classified, sensitive, or restricted material.")

with st.sidebar:
    st.header("Local model (optional)")
    model_path = st.text_input("Local Hugging Face model folder", value="")
    st.caption("Leave blank to use the deterministic offline baseline. No model is downloaded automatically.")
    use_model = st.checkbox("Use local model if configured", value=False)
    st.divider()
    st.write("Safety boundary: document explanation only. Operational, targeting, weapons-use, or classified assistance is out of scope.")

uploaded = st.file_uploader("Upload a text-based PDF", type=["pdf"])
text_input = st.text_area("Or paste sample document text", height=180)
if st.button("Analyze", type="primary", disabled=not (uploaded or text_input.strip())):
    try:
        source = extract_pdf(uploaded) if uploaded else text_input
        scope = check_scope(source)
        if not scope["allowed"]:
            st.error(scope["message"])
        elif not source.strip():
            st.error("No extractable text was found. Scanned PDFs require OCR, which is not included in this build.")
        else:
            model = LocalModel(model_path) if use_model and model_path.strip() else None
            result = analyze(source, model=model)
            st.session_state["result"] = result
            st.session_state["source"] = source
    except Exception as e:
        st.error(f"Processing error: {e}")

if "result" in st.session_state:
    r = st.session_state["result"]
    st.subheader("Acronym candidates")
    if not r["acronyms"]:
        st.info("No glossary matches found.")
    for a in r["acronyms"]:
        st.markdown(f"**{a['term']} → {a['expansion']}**")
        st.caption(f"Context score: {a['context_score']} | Human review required: {'Yes' if a['needs_review'] else 'Recommended'}")
        st.write(a["context"])
    st.subheader("Summary")
    st.write(r["summary"])
    st.caption(f"Method: {r['summary_method']}")
    st.subheader("Grounding / safety review")
    st.write(f"Lexical review flags: {len(r['grounding_flags'])}")
    for f in r["grounding_flags"]:
        st.write("• " + f)
    st.write(f"Safety decision: {r['safety']['decision']}")
    st.download_button("Download result JSON", json.dumps(r, indent=2, ensure_ascii=False),
                       file_name="analysis_result.json", mime="application/json")
    with st.expander("Original extracted text"):
        st.text(st.session_state["source"])
