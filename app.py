import streamlit as st
from graph import graph
from fpdf import FPDF
from urllib.parse import urlparse

# ---------------------------------------------------
# Page Config
# ---------------------------------------------------
st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="🔎",
    layout="wide",
)

# ---------------------------------------------------
# Custom CSS
# ---------------------------------------------------
st.markdown("""
<style>

/* Hide Streamlit Branding */
#MainMenu {visibility:hidden;}
footer {visibility:hidden;}
header {visibility:hidden;}

/* Reduce top padding */
.block-container{
    padding-top:2rem;
    padding-bottom:2rem;
    max-width:1400px;
}

/* Better spacing */
div[data-testid="stMetric"]{
    border:1px solid #E5E7EB;
    border-radius:12px;
    padding:10px;
}

/* Source Cards */
.source-card{
    border:1px solid #E5E7EB;
    border-radius:12px;
    padding:14px;
    margin-bottom:12px;
    background:white;
}

.source-title{
    font-weight:600;
    font-size:16px;
}

.source-url{
    color:#6B7280;
    font-size:13px;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# Header
# ---------------------------------------------------
st.title("AI Research Assistant")

st.caption(
    "Generate structured, evidence-backed research reports powered by AI."
)

# ---------------------------------------------------
# PDF
# ---------------------------------------------------
def export_pdf(text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=11)

    for line in text.split("\n"):
        pdf.multi_cell(0, 8, line)

    return pdf.output(dest="S").encode("latin-1")


# ---------------------------------------------------
# Session State
# ---------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []

if "latest_report" not in st.session_state:
    st.session_state.latest_report = ""

if "latest_summary" not in st.session_state:
    st.session_state.latest_summary = []

# ---------------------------------------------------
# Sidebar
# ---------------------------------------------------
with st.sidebar:

    st.header("History")

    if not st.session_state.history:
        st.caption("No research yet.")

    for item in reversed(st.session_state.history):

        if st.button(
            item["query"],
            use_container_width=True
        ):
            st.session_state.latest_report = item["report"]
            st.session_state.latest_summary = item["summary"]

# ---------------------------------------------------
# Search Bar
# ---------------------------------------------------
search_col, button_col = st.columns([8,1])

with search_col:

    query = st.text_input(
        "",
        placeholder="Ask a research question...",
        label_visibility="collapsed"
    )

with button_col:
    run = st.button(
        "Research",
        use_container_width=True
    )

# ---------------------------------------------------
# Run Graph
# ---------------------------------------------------
if run and query:

    with st.status("Conducting research...", expanded=True) as status:

        st.write("🔍 Searching the web...")
        result = graph.invoke({"query": query})

        report = result.get("report", "No report generated.")
        summaries = result.get("summary", [])

        st.write("📝 Generating report...")
        st.write("📚 Collecting citations...")

        status.update(
            label="Research Complete",
            state="complete"
        )

    st.session_state.latest_report = report
    st.session_state.latest_summary = summaries

    st.session_state.history.append({
        "query": query,
        "report": report,
        "summary": summaries
    })

# ---------------------------------------------------
# Metrics
# ---------------------------------------------------
if st.session_state.latest_report:

    words = len(st.session_state.latest_report.split())
    sources = len(st.session_state.latest_summary)
    reading = max(1, words // 220)

    m1, m2, m3 = st.columns(3)

    m1.metric("Words", f"{words:,}")
    m2.metric("Sources", sources)
    m3.metric("Read Time", f"{reading} min")

    st.write("")

# ---------------------------------------------------
# Main Layout
# ---------------------------------------------------

# ===================================================
# REPORT
# ===================================================
if st.session_state.latest_report:

    with st.container(border=True):

        st.subheader("Research Report")

        st.markdown(st.session_state.latest_report)

    st.write("")

    pdf_bytes = export_pdf(
        st.session_state.latest_report
    )

    st.download_button(
        "⬇ Download PDF",
        pdf_bytes,
        file_name="research_report.pdf",
        mime="application/pdf"
    )

# ===================================================
# SOURCES
# ===================================================
st.subheader("Sources")

if st.session_state.latest_summary:

    for source in st.session_state.latest_summary:

        url = source.get("url", "")
        summary = source.get("summary", "")

        domain = (
            urlparse(url).netloc.replace("www.","")
            if url else
            "Unknown"
        )

        with st.container(border=True):

            st.markdown(f"**🌐 {domain}**")

            if url:
                st.caption(url)

            st.write(summary)

            if url:
                st.link_button(
                    "Open Source",
                    url,
                    use_container_width=True
                )

else:

    st.info("Run a search to view sources.")