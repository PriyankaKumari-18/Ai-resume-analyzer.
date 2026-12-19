"""Interactive resume dashboard. Run with: python -m streamlit run app.py"""
from hashlib import sha256
from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analyzer import analyze_resume
from database import clear_history, get_history, save_analysis
from parser import extract_text
from report import generate_report

BASE = Path(__file__).resolve().parent
PURPLE = "#6951d8"
INK = "#20243d"
TEAL = "#0c927b"
AMBER = "#bb721a"
MUTED = "#64708a"

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

# Styling uses fixed values only. User-provided text is never inserted into CSS.
st.markdown("""
<style>
.stApp { background: #f6f7fc; color: #20243d; }
[data-testid="stHeader"] { background: rgba(246,247,252,.94); }
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 1320px; padding-top: 2.1rem; padding-bottom: 3rem;
}
[data-testid="stSidebar"] { background: #edf0fa; border-right: 1px solid #dfe3f2; }
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 { color: #2e2852; }
h1,h2,h3 { letter-spacing: -0.035em; }
.hero {
    background: linear-gradient(115deg, #28204f 0%, #5036a1 59%, #765ce2 100%);
    border-radius: 22px; padding: 32px 36px; color: #fff;
    box-shadow: 0 12px 32px rgba(67,48,132,.16); margin-bottom: 20px;
    overflow: hidden; position: relative;
}
.hero::after {
    content: ""; position: absolute; right: -62px; top: -84px;
    width: 300px; height: 300px; border-radius: 50%;
    border: 45px solid rgba(255,255,255,.075); pointer-events: none;
}
.hero h1 { color: #fff; font-size: clamp(2rem, 4vw, 2.85rem);
    margin: 0 0 9px; font-weight: 750; line-height: 1.12; position: relative; z-index: 1; }
.hero p { color: #eeeaff; font-size: 1.03rem; margin: 0; max-width: 660px;
    position: relative; z-index: 1; line-height: 1.55; }
.brand { font-size: 1.13rem; font-weight: 800; color: #38276e; letter-spacing: -.03em;
    padding: 10px 0 8px; }
.brand-mark { display: inline-flex; align-items: center; justify-content: center;
    background: #6951d8; color: white; width: 31px; height: 31px;
    border-radius: 9px; margin-right: 8px; font-weight: 800; font-size: .95rem; }
.stTabs [data-baseweb="tab-list"] { gap: 18px; border-bottom: 1px solid #e0e4f1; }
.stTabs [data-baseweb="tab"] { font-weight: 650; padding: 10px 7px; }
.stTabs [aria-selected="true"] { color: #6951d8; }
[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #e1e5f0; background: #fff; border-radius: 16px;
}
[data-testid="stFileUploaderDropzone"] {
    background: #f4f2fd; border: 1px dashed #afa4e9; border-radius: 12px;
}
[data-testid="stFileUploaderDropzone"] button { border-radius: 9px; }
.stTextArea textarea, .stTextInput input { border-radius: 10px; }
.stButton button, .stDownloadButton button { border-radius: 10px; font-weight: 650; min-height: 43px; }
.stButton button[kind="primary"] {
    background: linear-gradient(110deg,#6450d1,#805be5); color: #fff; border: none;
    box-shadow: 0 4px 13px rgba(105,81,216,.22);
}
.stButton button[kind="primary"]:hover { filter: brightness(1.07); color: white; }
.metric-card {
    min-height: 112px; background: #fff; border: 1px solid #e1e5f0;
    border-left: 4px solid var(--accent); border-radius: 14px; padding: 15px 17px;
    margin-bottom: 3px; box-shadow: 0 2px 10px rgba(35,42,75,.035);
}
.metric-label { color: #57627b; font-size: 13px; font-weight: 600; }
.metric-value { color: var(--accent); font-size: clamp(1.65rem,3vw,2.35rem);
    font-weight: 760; letter-spacing: -.05em; line-height: 1.25; margin-top: 6px; }
.metric-note { color: #68738b; font-size: 12px; line-height: 1.35; margin-top: 3px; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 9px 0 15px; }
.chip { display: inline-block; border-radius: 9px; padding: 6px 11px;
    font-size: 13px; font-weight: 650; line-height: 1.3; }
.chip.match { background: #e2f6ef; color: #086c59; border: 1px solid #bce9dd; }
.chip.gap { background: #fff0da; color: #93520d; border: 1px solid #f1d4a6; }
.chip.other { background: #eeebfc; color: #5840b7; border: 1px solid #ddd6f9; }
.check-row { display: flex; align-items: center; justify-content: space-between;
    gap: 10px; padding: 11px 0; border-bottom: 1px solid #edf0f6; }
.check-row:last-child { border-bottom: 0; }
.check-status { font-size: 12px; font-weight: 650; padding: 4px 9px; border-radius: 6px; }
.check-yes { background: #e2f6ef; color: #086c59; }
.check-no { background: #fff0da; color: #93520d; }
.tip { padding: 13px 15px; background: #f7f5fd; border-left: 3px solid #8873e3;
    color: #35304e; border-radius: 7px; margin: 8px 0; line-height: 1.55; font-size: .93rem; }
.empty { background:#fff; border: 1px dashed #d7d9e9; border-radius: 16px;
    text-align: center; padding: 35px 18px; color: #64708a; }
.empty strong { color: #34314e; display: block; font-size: 1.15rem; margin-bottom: 5px; }
@media (max-width: 640px) {
    .hero { padding: 24px 20px; }
    .metric-card { min-height: 95px; padding: 12px; }
}
@media (prefers-reduced-motion: no-preference) {
    @keyframes reveal { from { opacity: .55; transform: translateY(4px); }
        to { opacity: 1; transform: translateY(0); } }
    .hero, .metric-card { animation: reveal .35s ease-out; }
}
</style>
""", unsafe_allow_html=True)


def metric_card(label, value, note, color):
    st.markdown(
        f'<div class="metric-card" style="--accent:{color}">'
        f'<div class="metric-label">{escape(str(label))}</div>'
        f'<div class="metric-value">{escape(str(value))}</div>'
        f'<div class="metric-note">{escape(str(note))}</div></div>',
        unsafe_allow_html=True,
    )


def skill_chips(skills, kind):
    if not skills:
        st.caption("None detected")
        return
    spans = "".join(f'<span class="chip {kind}">{escape(s)}</span>' for s in skills)
    st.markdown(f'<div class="chips">{spans}</div>', unsafe_allow_html=True)


def chart_style(fig, height=275):
    fig.update_layout(
        height=height, margin=dict(l=16, r=16, t=22, b=18),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", color=INK, size=13),
        hoverlabel=dict(bgcolor="#ffffff", font_color=INK),
    )
    return fig


def score_gauge(score):
    color = TEAL if score >= 70 else PURPLE if score >= 40 else AMBER
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score,
        number=dict(suffix="%", font=dict(size=42, color=color)),
        gauge=dict(
            axis=dict(range=[0, 100], tickvals=[0, 25, 50, 75, 100],
                      tickfont=dict(size=11, color=MUTED), ticks=""),
            bar=dict(color=color, thickness=0.7),
            bgcolor="#e9eaf4", borderwidth=0,
            steps=[
                dict(range=[0, 40], color="#f8e9d6"),
                dict(range=[40, 70], color="#eeebfc"),
                dict(range=[70, 100], color="#dcf2eb"),
            ],
        ),
    ))
    return chart_style(fig, 245)


def skills_donut(result):
    matched, missing = len(result["matched_skills"]), len(result["missing_skills"])
    fig = go.Figure(go.Pie(
        labels=["Matched", "Not detected"], values=[matched, missing],
        hole=.7, sort=False, direction="clockwise",
        marker=dict(colors=[TEAL, "#e7ac60"], line=dict(color="#fff", width=3)),
        textinfo="none", hovertemplate="%{label}: %{value} (%{percent})<extra></extra>",
    ))
    fig.add_annotation(text=f"<b>{matched + missing}</b><br>job skills",
                       x=.5, y=.5, showarrow=False, font=dict(size=16, color=INK))
    fig.update_layout(legend=dict(orientation="h", x=.5, xanchor="center",
                                  y=-.08, yanchor="top"))
    return chart_style(fig, 240)


def scoring_chart(result):
    labels, values, colors = ["Text similarity"], [result["text_similarity"]], ["#9179e4"]
    if result["skill_coverage"] is not None:
        labels.insert(0, "Skill coverage")
        values.insert(0, result["skill_coverage"])
        colors.insert(0, TEAL)
    fig = go.Figure(go.Bar(x=values, y=labels, orientation="h",
                           marker_color=colors, text=[f"{v:.1f}%" for v in values],
                           textposition="auto", hovertemplate="%{y}: %{x:.1f}%<extra></extra>"))
    fig.update_xaxes(range=[0, 100], ticksuffix="%", gridcolor="#edf0f6", zeroline=False)
    fig.update_yaxes(autorange="reversed")
    return chart_style(fig, 177)


with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-mark">R</span>Resume Analyzer</div>',
                unsafe_allow_html=True)
    st.divider()
    st.subheader("Settings")
    demo = st.toggle("Try sample resume", help="Use the included fictional resume and job description.")
    save = st.toggle("Save score history", value=False,
                     help="Save only scores, counts and timestamps to the local database.")
    st.divider()
    with st.expander("How scoring works", expanded=False):
        st.markdown("**70%** detected skill coverage")
        st.markdown("**30%** TF-IDF text similarity")
        st.caption("If no job skills are recognized, text similarity alone is used. This is a heuristic, not an official ATS score.")
    st.caption("Local analysis · No external AI API required. Avoid uploading private resumes to untrusted servers.")

st.markdown('''
<div class="hero">
  <h1>AI Resume Analyzer</h1>
  <p>Find out how your resume aligns with a target role, discover skill gaps
  and get practical recommendations.</p>
</div>
''', unsafe_allow_html=True)

if "result" not in st.session_state:
    st.session_state.result = None
if st.session_state.get("last_demo") != demo:
    st.session_state.result = None
    st.session_state.last_demo = demo
    st.session_state.job_text = (BASE / "samples/job_description.txt").read_text(encoding="utf-8") if demo else ""

analysis_tab, history_tab = st.tabs(["Resume analysis", "Score history"])
with analysis_tab:
    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(border=True):
            st.subheader("Your resume")
            upload = st.file_uploader("Upload a resume", type=["pdf", "docx", "txt"],
                                      disabled=demo, help="PDF, Word or text; up to 10 MB.")
            if demo:
                st.success("Sample resume loaded")
                with st.expander("Preview sample"):
                    st.text((BASE / "samples/sample_resume.txt").read_text(encoding="utf-8"))
            elif upload is not None:
                st.success(f"File ready · {upload.size / 1024:.1f} KB")
            else:
                st.caption("Choose a file to begin, or turn on the sample resume in Settings.")
    with right:
        with st.container(border=True):
            st.subheader("Target job")
            job = st.text_area("Job description", height=174, key="job_text", max_chars=30000,
                               placeholder="Paste the role description, required skills and qualifications here.")
            st.caption(f"{len(job.split())} words")

    ready = bool(job.strip() and (demo or upload is not None))
    data = upload.getvalue() if upload is not None and not demo else b""
    input_key = (demo, sha256(data).hexdigest(), sha256(job.encode()).hexdigest())
    if st.button("Analyze resume", type="primary", use_container_width=True, disabled=not ready):
        st.session_state.result = None
        try:
            with st.spinner("Extracting text and comparing skills..."):
                resume = ((BASE / "samples/sample_resume.txt").read_text(encoding="utf-8")
                          if demo else extract_text(upload.name, data))
                result = analyze_resume(resume, job)
            st.session_state.result = result
            st.session_state.result_input = input_key
            if save:
                try:
                    save_analysis(result)
                    st.toast("Analysis saved to history.", icon="✅")
                except Exception:
                    st.warning("Analysis completed, but history could not be saved.")
        except ValueError as exc:
            st.error(str(exc))
        except Exception:
            st.error("Analysis could not be completed. Check the file and try again.")

    result = st.session_state.result
    if result is None:
        st.markdown('<div class="empty"><strong>Your analysis will appear here</strong>'
                    'Upload a resume and paste a job description to see match scores, '
                    'skill insights and recommendations.</div>', unsafe_allow_html=True)
    else:
        if input_key != st.session_state.get("result_input"):
            st.warning("Inputs have changed. Analyze again to refresh these results.")
        st.markdown("### Analysis overview")
        columns = st.columns(4, gap="small")
        metrics = [
            ("Estimated match", f"{result['score']:.1f}%", "Resume relevance", PURPLE),
            ("Matched skills", len(result["matched_skills"]), "Detected in both", TEAL),
            ("Skills not detected", len(result["missing_skills"]), "Job keywords to review", AMBER),
            ("Resume length", result["word_count"], "Words extracted", "#3770ac"),
        ]
        for column, (label, value, note, color) in zip(columns, metrics):
            with column:
                metric_card(label, value, note, color)

        a, b = st.columns([1, 1], gap="medium")
        with a:
            with st.container(border=True):
                st.markdown("#### Estimated match score")
                st.plotly_chart(score_gauge(result["score"]), use_container_width=True,
                                config={"displayModeBar": False}, key="score-gauge")
                st.caption("An explainable text and skill relevance estimate, not an official ATS result.")
        with b:
            with st.container(border=True):
                st.markdown("#### Job skill coverage")
                if result["job_skills"]:
                    st.plotly_chart(skills_donut(result), use_container_width=True,
                                    config={"displayModeBar": False}, key="skill-donut")
                    st.caption(f"{result['skill_coverage']:.1f}% of recognized job skills detected in the resume.")
                else:
                    st.info("No known job skills were recognized. The estimate uses text similarity alone.")

        with st.container(border=True):
            st.markdown("#### Score breakdown")
            st.plotly_chart(scoring_chart(result), use_container_width=True,
                            config={"displayModeBar": False}, key="score-breakdown")

        skills_tab, checklist_tab, recommendations_tab = st.tabs(
            ["Skill insights", "Resume checklist", "Recommendations"])
        with skills_tab:
            with st.container(border=True):
                st.markdown("#### Explore detected skills")
                search_col, filter_col = st.columns([2, 1])
                with search_col:
                    query = st.text_input("Search skills", placeholder="e.g. Python, SQL").strip().casefold()
                with filter_col:
                    skill_filter = st.selectbox("Filter by", ["All", "Matched", "Not detected", "All resume skills"])
                if skill_filter in ("All", "Matched"):
                    st.markdown("**Matched skills**")
                    skill_chips([s for s in result["matched_skills"] if query in s.casefold()], "match")
                if skill_filter in ("All", "Not detected"):
                    st.markdown("**Job skills not detected in your resume**")
                    skill_chips([s for s in result["missing_skills"] if query in s.casefold()], "gap")
                if skill_filter == "All resume skills":
                    st.markdown("**All detected resume skills**")
                    skill_chips([s for s in result["resume_skills"] if query in s.casefold()], "other")
                st.caption("These are keyword mentions, not verified skill proficiency.")
        with checklist_tab:
            a, b = st.columns(2, gap="medium")
            with a:
                with st.container(border=True):
                    st.markdown("#### Resume sections")
                    for section, detected in result["sections"].items():
                        css = "check-yes" if detected else "check-no"
                        status = "Detected" if detected else "Not detected"
                        st.markdown(f'<div class="check-row"><span>{escape(section)}</span>'
                                    f'<span class="check-status {css}">{status}</span></div>',
                                    unsafe_allow_html=True)
                    st.caption("Some sections may be missed in unusual layouts. Not all sections are necessary for every role.")
            with b:
                with st.container(border=True):
                    st.markdown("#### Contact details")
                    st.caption("Hidden by default to protect your privacy.")
                    with st.expander("Show detected contact details"):
                        for key, value in result["contact"].items():
                            st.text(f"{key.replace('_', ' ').title()}: {value or 'Not detected'}")
                        st.caption("Automatic name and phone detection can be imperfect.")
        with recommendations_tab:
            with st.container(border=True):
                st.markdown("#### Recommended improvements")
                for item in result["suggestions"]:
                    st.markdown(f'<div class="tip">{escape(item)}</div>', unsafe_allow_html=True)

        download_col, reset_col = st.columns([3, 1])
        with download_col:
            st.download_button("Download analysis report", generate_report(result),
                               file_name="resume_analysis.txt", mime="text/plain", use_container_width=True)
        with reset_col:
            if st.button("Clear results", use_container_width=True):
                st.session_state.result = None
                st.rerun()

with history_tab:
    st.markdown("### Analysis history")
    st.caption("Optional score history is local to this installation. Keep history disabled on shared deployments.")
    try:
        history = get_history()
        if history:
            df = pd.DataFrame(history)
            trend = df.sort_values("id")
            a, b, c = st.columns(3)
            with a:
                metric_card("Saved analyses", len(df), "Most recent 100", PURPLE)
            with b:
                metric_card("Latest score", f"{df.iloc[0]['score']:.1f}%", "Most recent analysis", TEAL)
            with c:
                metric_card("Average score", f"{df['score'].mean():.1f}%", "Across displayed history", "#3770ac")
            with st.container(border=True):
                st.markdown("#### Score over time")
                fig = go.Figure(go.Scatter(x=list(range(1, len(trend)+1)), y=trend["score"],
                                           mode="lines+markers", line=dict(color=PURPLE, width=3),
                                           marker=dict(size=8, color=TEAL),
                                           fill="tozeroy", fillcolor="rgba(105,81,216,.08)",
                                           hovertemplate="Analysis %{x}: %{y:.1f}%<extra></extra>"))
                fig.update_yaxes(range=[0, 100], ticksuffix="%", gridcolor="#edf0f6")
                fig.update_xaxes(title="Saved analysis", dtick=max(1, len(trend)//8), showgrid=False)
                st.plotly_chart(chart_style(fig, 300), use_container_width=True,
                                config={"displayModeBar": False}, key="history-chart")
            st.dataframe(df.drop(columns=["id"]), hide_index=True, use_container_width=True)
            st.download_button("Download history CSV", df.to_csv(index=False), file_name="analysis_history.csv",
                               mime="text/csv")
            with st.expander("Manage history"):
                confirmed = st.checkbox("Confirm deleting all local score history")
                if st.button("Delete all history", disabled=not confirmed):
                    clear_history()
                    st.rerun()
        else:
            st.markdown('<div class="empty"><strong>No saved analyses yet</strong>'
                        'Turn on Save score history in Settings to track your results here.</div>',
                        unsafe_allow_html=True)
    except Exception:
        st.warning("The local history database is unavailable.")
