import streamlit as st
import requests
import pandas as pd
import re
import plotly.graph_objects as go
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

API = "https://insurellm.onrender.com"

st.set_page_config(page_title="Insurance AI Underwriting", layout="wide")

# ---------------- HEADER ----------------
st.markdown("""
<div style="
    background: linear-gradient(90deg, #1f4cff, #00c6ff);
    padding: 20px;
    border-radius: 12px;
    color: white;
">
    <h1>📄 Insurance Policy Analyzer</h1>
    <p>AI-powered underwriting decision system</p>
</div>
""", unsafe_allow_html=True)

st.write("")

# ---------------- SESSION ----------------
if "old_id" not in st.session_state:
    st.session_state.old_id = None
if "new_id" not in st.session_state:
    st.session_state.new_id = None
if "result" not in st.session_state:
    st.session_state.result = None

# ---------------- HELPERS ----------------
def extract_risk_level(text):
    match = re.search(r"Risk Impact:\s*(.*)", text)
    return match.group(1).strip() if match else "Unknown"

def get_risk_color(risk):
    risk = risk.lower()
    if "low" in risk: return "#28a745", "🟢 LOW RISK"
    if "medium" in risk: return "#ff9800", "🟠 MEDIUM RISK"
    if "high" in risk: return "#e53935", "🔴 HIGH RISK"
    return "#9e9e9e", "UNKNOWN"

def extract_numeric(value):
    nums = re.findall(r"\d+", value.replace(",", ""))
    if nums: return int(nums[0])
    value = value.lower()
    if "basic" in value: return 1
    if "standard" in value: return 2
    if "comprehensive" in value: return 3
    return 0

def parse_output(text):
    table_data = []
    scores = {}

    table_match = re.search(r"\| Attribute.*?\n(.*?)\n\n", text, re.S)
    if table_match:
        rows = table_match.group(1).strip().split("\n")
        for row in rows:
            cols = [c.strip() for c in row.split("|") if c.strip()]
            if len(cols) == 4:
                table_data.append(cols)

    df = pd.DataFrame(table_data, columns=["Attribute", "Old", "New", "Change"])

    score_matches = re.findall(r"([A-Za-z\s]+):\s*(-?\d+)", text)
    for k, v in score_matches:
        scores[k.strip()] = int(v)

    return df, scores

def plot_radar_chart(df):
    attributes, old_vals, new_vals = [], [], []

    for _, row in df.iterrows():
        old_v = extract_numeric(str(row["Old"]))
        new_v = extract_numeric(str(row["New"]))
        if old_v == 0 and new_v == 0:
            continue

        attributes.append(row["Attribute"])
        old_vals.append(old_v)
        new_vals.append(new_v)

    if not attributes:
        return None

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=old_vals, theta=attributes, fill='toself', name='OLD'))
    fig.add_trace(go.Scatterpolar(r=new_vals, theta=attributes, fill='toself', name='NEW'))
    return fig

def generate_pdf(text):
    file_path = "underwriting_report.pdf"
    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()

    content = [Paragraph("Insurance Underwriting Report", styles["Title"]), Spacer(1, 10)]

    for line in text.split("\n"):
        content.append(Paragraph(line, styles["Normal"]))
        content.append(Spacer(1, 6))

    doc.build(content)
    return file_path


# ---------------- UPLOAD ----------------
col1, col2 = st.columns(2)

with col1:
    old = st.file_uploader("Upload OLD Policy", type="pdf")
with col2:
    new = st.file_uploader("Upload NEW Policy", type="pdf")

collection_name = st.text_input("Collection Name", value="default")

# ---------------- INGEST ----------------
if st.button("📥 Ingest Policies"):
    if not old or not new:
        st.error("Upload both documents")
        st.stop()

    r1 = requests.post(f"{API}/ingest", files={"file": old},
                       data={"collection_name": collection_name, "doc_type": "old"})
    r2 = requests.post(f"{API}/ingest", files={"file": new},
                       data={"collection_name": collection_name, "doc_type": "new"})

    if r1.status_code != 200 or r2.status_code != 200:
        st.error("Ingest failed")
        st.stop()

    st.session_state.old_id = r1.json()["doc_id"]
    st.session_state.new_id = r2.json()["doc_id"]
    st.success("✅ Ingested successfully")

# ---------------- COMPARE ----------------
if st.button("🔍 Compare Policies"):
    if not st.session_state.old_id:
        st.warning("Ingest first")
        st.stop()

    r = requests.post(f"{API}/compare", data={
        "old_doc_id": st.session_state.old_id,
        "new_doc_id": st.session_state.new_id,
        "collection_name": collection_name
    })

    st.session_state.result = r.json()

# ---------------- DISPLAY ----------------
if st.session_state.result:

    result = st.session_state.result

    # Risk Badge
    risk = extract_risk_level(result["analysis"])
    color, label = get_risk_color(risk)

    st.markdown(f"""
    <div style="background:{color};padding:15px;border-radius:10px;color:white;text-align:center;font-size:20px;">
        {label}
    </div>
    """, unsafe_allow_html=True)

    # Summaries
    c1, c2 = st.columns(2)
    c1.info(result["old_policy"])
    c2.info(result["new_policy"])

    # Parse FIRST
    df, scores = parse_output(result["analysis"])

    # Table
    st.dataframe(df)

    # Mini Graphs
    cols = st.columns(3)
    idx = 0
    for _, row in df.iterrows():
        chart_df = pd.DataFrame({
            "Policy": ["OLD", "NEW"],
            "Value": [extract_numeric(str(row["Old"])), extract_numeric(str(row["New"]))]
        })

        with cols[idx]:
            st.markdown(f"### {row['Attribute']}")  # 🔥 SHOW ATTRIBUTE NAME
            st.bar_chart(chart_df.set_index("Policy"), height=180)

    # Radar
    st.subheader("📊 Radar Chart")
    fig = plot_radar_chart(df)
    if fig:
        st.plotly_chart(fig)

    # Report
    st.subheader("🧾 Report")
    st.markdown(result["analysis"])

    # PDF
    pdf_path = generate_pdf(result["analysis"])
    with open(pdf_path, "rb") as f:
        st.download_button("Download PDF", f, "report.pdf")