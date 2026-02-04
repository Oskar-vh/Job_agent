import streamlit as st
import re, os, sys

UI_DIR = os.path.dirname(os.path.abspath(__file__))
AGENT_DIR = os.path.dirname(UI_DIR)
sys.path.append(AGENT_DIR)
from agent import run_agent_logic

st.set_page_config(page_title="Canva Editor", layout="wide")

st.markdown("""
    <style>
    .stTextArea textarea { background-color: #1e1e1e; color: #ffffff; font-size: 16px; }
    .job-header { background-color: #1a1c23; padding: 20px; border-radius: 10px; border-bottom: 4px solid #00ff00; margin-bottom: 25px; }
    </style>
""", unsafe_allow_html=True)

st.title("🎨 Canva Ansøgnings-Editor")

with st.sidebar:
    st.header("Filer")
    cv = st.file_uploader("Upload CV", type=["pdf"])
    model = st.file_uploader("Upload Stil-eksempel", type=["pdf"])

col1, col2 = st.columns(2)
with col1: city = st.text_input("By", "Aarhus")
with col2: niche = st.text_input("Niche", "Power Automate")
radius = st.slider("Radius (km)", 0, 100, 25)

if st.button("Generer forslag 🚀", use_container_width=True):
    if cv and model:
        with st.spinner("Skaber din ansøgning..."):
            st.session_state['res'] = run_agent_logic(city, niche, str(radius), cv, model)
    else:
        st.error("Upload begge PDF-filer først.")

if 'res' in st.session_state:
    res = st.session_state['res']


    # Robust udtrækning med regex
    def extract(start_tag, end_tag, text):
        pattern = rf"{start_tag}(.*?){end_tag}"
        match = re.search(pattern, text, re.DOTALL)
        return match.group(1).strip() if match else "Kunne ikke udtrække tekst - prøv igen."


    v = re.search(r"VIRKSOMHED:\s*(.*)", res).group(1) if "VIRKSOMHED:" in res else "Fundet Job"
    link = re.search(r"LINK:\s*(.*)", res).group(1) if "LINK:" in res else None
    hoved_txt = extract("START_HOVED", "SLUT_HOVED", res)
    side_txt = extract("START_SIDEBAR", "SLUT_SIDEBAR", res)

    st.markdown(f'<div class="job-header"><b>Virksomhed:</b> {v}</div>', unsafe_allow_html=True)
    if link: st.link_button("🔗 ÅBN JOBANNONCE", link.strip(), use_container_width=True)

    st.divider()

    c1, c2 = st.columns([2, 1])
    with c1:
        st.subheader("⬅️ Hovedtekst")
        final_h = st.text_area("Ret din profiltekst her:", value=hoved_txt, height=450)
    with c2:
        st.subheader("➡️ Sidebar")
        final_s = st.text_area("Ret dine bullets her:", value=side_txt, height=450)

    # Download
    output = f"VIRKSOMHED: {v}\n\n--- HOVEDTEKST ---\n{final_h}\n\n--- SIDEBAR ---\n{final_s}"
    st.download_button("💾 Download til Canva", output, file_name=f"Canva_{v}.txt", use_container_width=True)