"""
TalentRank AI — Streamlit Demo Application
============================================
Interactive demo for the TalentRank AI ranking engine.
Allows recruiters to upload a JD, run ranking on sample candidates,
and visualize results with score breakdowns.

Run with: streamlit run app.py
"""
import sys
import json
import time
from pathlib import Path

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TalentRank AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem; border-radius: 12px; margin-bottom: 2rem;
        text-align: center; color: white;
    }
    .main-header h1 { font-size: 2.5rem; font-weight: 700; margin: 0; }
    .main-header p { font-size: 1.1rem; opacity: 0.9; margin-top: 0.5rem; }

    .metric-card {
        background: white; border: 1px solid #e2e8f0;
        border-radius: 10px; padding: 1.2rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .metric-card h3 { font-size: 0.85rem; color: #64748b; margin: 0; font-weight: 500; }
    .metric-card .value { font-size: 2rem; font-weight: 700; color: #1e293b; }

    .candidate-card {
        background: white; border: 1px solid #e2e8f0;
        border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        border-left: 4px solid #667eea;
    }
    .candidate-card .rank-badge {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white; font-weight: 700; font-size: 1.2rem;
        padding: 0.4rem 0.8rem; border-radius: 8px;
        display: inline-block;
    }
    .score-bar {
        height: 8px; border-radius: 4px;
        background: linear-gradient(90deg, #667eea, #764ba2);
    }
    .tag {
        display: inline-block; padding: 2px 8px;
        background: #f1f5f9; border-radius: 4px;
        font-size: 0.75rem; color: #475569;
        margin: 2px;
    }

    .pipeline-step {
        background: #f8fafc; border-radius: 8px; padding: 0.8rem 1rem;
        margin: 0.3rem 0; display: flex; align-items: center;
    }
    .step-icon { font-size: 1.2rem; margin-right: 0.7rem; }
    .step-text { font-size: 0.9rem; color: #374151; }
</style>
""", unsafe_allow_html=True)


# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🎯 TalentRank AI</h1>
    <p>Explainable Hybrid AI Candidate Discovery & Ranking Engine</p>
    <p style="opacity: 0.7; font-size: 0.9rem;">India Runs – Data & AI Challenge by Redrob</p>
</div>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")

    data_source = st.selectbox(
        "Candidate Source",
        ["Sample Candidates (25)", "Full Dataset (candidates.jsonl)"],
    )

    st.markdown("---")
    st.markdown("### 📊 Scoring Weights")

    w_semantic = st.slider("Semantic Match", 0.0, 1.0, 0.35, 0.05)
    w_career = st.slider("Career Intelligence", 0.0, 1.0, 0.20, 0.05)
    w_experience = st.slider("Experience Fit", 0.0, 1.0, 0.15, 0.05)
    w_behavior = st.slider("Behavioral Signals", 0.0, 1.0, 0.15, 0.05)
    w_education = st.slider("Education", 0.0, 1.0, 0.05, 0.05)
    w_cert = st.slider("Certifications", 0.0, 1.0, 0.05, 0.05)
    w_consistency = st.slider("Profile Consistency", 0.0, 1.0, 0.05, 0.05)

    total_weight = w_semantic + w_career + w_experience + w_behavior + w_education + w_cert + w_consistency
    if abs(total_weight - 1.0) > 0.01:
        st.warning(f"⚠️ Weights sum to {total_weight:.2f} (should be 1.0)")
    else:
        st.success(f"✅ Weights sum: {total_weight:.2f}")

    st.markdown("---")
    st.markdown("### 🔧 About")
    st.markdown("""
    **TalentRank AI** uses:
    - 🧠 Semantic NLP (Sentence Transformers)
    - 📈 Career Intelligence
    - 🎓 Education Analysis
    - 📡 Behavioral Signals
    - 🛡️ Fraud Detection
    - 💡 Explainable AI
    """)


# ── Main Content ──────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["🚀 Run Ranking", "📊 Score Analytics", "🏗️ Architecture", "📋 Submission"])

with tab1:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### 📄 Job Description")
        jd_source = st.radio("JD Source", ["Upload DOCX", "Use Default JD", "Paste Text"])

        jd_text_input = ""
        if jd_source == "Paste Text":
            jd_text_input = st.text_area(
                "Paste Job Description",
                height=300,
                placeholder="Looking for an AI Engineer with 5-8 years experience in Python, TensorFlow, Docker..."
            )
        elif jd_source == "Upload DOCX":
            uploaded = st.file_uploader("Upload job_description.docx", type=["docx", "txt"])
            if uploaded:
                if uploaded.name.endswith(".txt"):
                    jd_text_input = uploaded.read().decode("utf-8")
                else:
                    st.info("DOCX uploaded. Will be parsed when running.")
        else:
            jd_path = Path("data/job_description.docx")
            if jd_path.exists():
                st.success(f"✅ Using: {jd_path}")
                jd_text_input = f"Using file: {jd_path}"
            else:
                st.warning("⚠️ data/job_description.docx not found. Please place the file in data/ directory.")

    with col2:
        st.markdown("### 🎛️ Pipeline Settings")
        stage1_top_k = st.number_input("Stage 1 Keep (TF-IDF)", 100, 5000, 500, 100)
        top_k_final = st.number_input("Final Top-K Output", 10, 100, 100, 10)

        st.markdown("**Pipeline Stages:**")
        stages = [
            ("📝", "JD Parsing (spaCy + Regex)"),
            ("🔍", "Stage 1: TF-IDF Sparse Retrieval"),
            ("🧠", "Stage 2: Semantic Embeddings"),
            ("📈", "Career Intelligence"),
            ("🎓", "Education Analysis"),
            ("📡", "Behavioral Signals"),
            ("🛡️", "Fraud Detection"),
            ("⚖️", "Hybrid Scoring"),
            ("💡", "Explainable AI"),
        ]
        for icon, desc in stages:
            st.markdown(f'<div class="pipeline-step"><span class="step-icon">{icon}</span><span class="step-text">{desc}</span></div>', unsafe_allow_html=True)

    st.markdown("---")

    run_col1, run_col2, run_col3 = st.columns([1, 2, 1])
    with run_col2:
        run_button = st.button("🚀 Run TalentRank AI", use_container_width=True, type="primary")

    if run_button:
        # Determine candidates file
        if "Sample" in data_source:
            cand_file = Path("data/sample_candidates.json")
            if not cand_file.exists():
                # Try the challenge path
                cand_file = Path("../[PUB] India_runs_data_and_ai_challenge/[PUB] India_runs_data_and_ai_challenge/India_runs_data_and_ai_challenge/sample_candidates.json")
        else:
            cand_file = Path("data/candidates.jsonl")

        if not cand_file.exists():
            st.error(f"❌ Candidate file not found: {cand_file}\nPlease place data files in data/ directory.")
        else:
            with st.spinner("🔄 Running TalentRank AI pipeline..."):
                try:
                    from rank import TalentRankPipeline
                    from parser.job_parser import JobParser

                    progress_bar = st.progress(0)
                    status = st.empty()

                    # Determine JD
                    jd_file = "data/job_description.docx"
                    if jd_text_input and not jd_text_input.startswith("Using file:"):
                        # Save pasted text temporarily
                        temp_jd = Path("output/temp_jd.txt")
                        temp_jd.write_text(jd_text_input, encoding="utf-8")
                        jd_file = str(temp_jd)

                    status.text("Parsing Job Description...")
                    progress_bar.progress(10)

                    pipeline = TalentRankPipeline()

                    status.text("Running full pipeline...")
                    progress_bar.progress(30)

                    out_path = pipeline.run(
                        candidates_file=str(cand_file),
                        jd_file=jd_file,
                        output_file="output/submission.csv",
                    )
                    progress_bar.progress(100)
                    status.text("✅ Pipeline complete!")

                    # Read results
                    import csv
                    rows = []
                    with open(out_path, "r", encoding="utf-8") as f:
                        rows = list(csv.DictReader(f))

                    st.success(f"✅ Ranked {len(rows)} candidates! Top score: {rows[0]['score']}")
                    st.session_state["ranked_rows"] = rows
                    st.session_state["pipeline_done"] = True

                except Exception as e:
                    st.error(f"Pipeline error: {e}")
                    import traceback
                    st.code(traceback.format_exc())

    # Display results if available
    if st.session_state.get("pipeline_done") and st.session_state.get("ranked_rows"):
        rows = st.session_state["ranked_rows"]
        st.markdown("---")
        st.markdown(f"### 🏆 Top-{min(20, len(rows))} Ranked Candidates")

        for row in rows[:20]:
            score_val = float(row.get("score", 0))
            score_pct = int(score_val * 100)
            rank = int(row.get("rank", 0))
            cid = row.get("candidate_id", "")
            reasoning = row.get("reasoning", "")

            medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"#{rank}"
            st.markdown(f"""
            <div class="candidate-card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <span class="rank-badge">{medal}</span>
                        <span style="margin-left: 10px; font-weight: 600; font-size: 1rem;">{cid}</span>
                    </div>
                    <div style="text-align: right;">
                        <span style="font-size: 1.5rem; font-weight: 700; color: #667eea;">{score_val:.4f}</span>
                    </div>
                </div>
                <div style="margin: 10px 0 5px; background: #f1f5f9; border-radius: 4px; height: 6px;">
                    <div class="score-bar" style="width: {score_pct}%;"></div>
                </div>
                <p style="color: #64748b; font-size: 0.85rem; margin: 8px 0 0;">{reasoning}</p>
            </div>
            """, unsafe_allow_html=True)

with tab2:
    st.markdown("### 📊 Score Analytics")

    if st.session_state.get("ranked_rows"):
        rows = st.session_state["ranked_rows"]
        scores = [float(r["score"]) for r in rows]

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f'<div class="metric-card"><h3>Top Score</h3><div class="value">{max(scores):.4f}</div></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-card"><h3>Mean Score</h3><div class="value">{sum(scores)/len(scores):.4f}</div></div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="metric-card"><h3>Min Score</h3><div class="value">{min(scores):.4f}</div></div>', unsafe_allow_html=True)
        with col4:
            st.markdown(f'<div class="metric-card"><h3>Candidates</h3><div class="value">{len(scores)}</div></div>', unsafe_allow_html=True)

        st.markdown("---")

        # Score distribution
        fig = px.histogram(
            x=scores, nbins=20,
            title="Score Distribution (Top-100 Candidates)",
            labels={"x": "Score", "y": "Count"},
            color_discrete_sequence=["#667eea"],
        )
        fig.update_layout(showlegend=False, plot_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

        # Score by rank line chart
        fig2 = px.line(
            x=list(range(1, len(scores) + 1)),
            y=scores,
            title="Score vs. Rank",
            labels={"x": "Rank", "y": "Score"},
            color_discrete_sequence=["#764ba2"],
        )
        fig2.update_layout(plot_bgcolor="white")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("📊 Run the pipeline first to see analytics.")

with tab3:
    st.markdown("### 🏗️ System Architecture")
    st.code("""
TalentRank AI — Two-Stage Retrieval Architecture

candidates.jsonl (~100K candidates, 487MB)
        │
        ▼ [ijson streaming — never loads full dataset]
┌─────────────────────────────────────────────────────────┐
│  Stage 1: Sparse TF-IDF Retrieval  O(n)                │
│  • TF-IDF vectorize JD + candidates in batches         │
│  • Min-heap maintains Top-5000                         │
│  • Removes ~95% of irrelevant candidates               │
└──────────────────────────┬──────────────────────────────┘
                           │ Top-5000 candidates
                           ▼
┌─────────────────────────────────────────────────────────┐
│  Stage 2: Intelligence Modules  O(m), m=5000           │
│                                                         │
│  Semantic     Career      Experience  Education         │
│  Matcher      Analyzer    Analyzer    Analyzer          │
│  (35%)        (20%)       (15%)       (5%+5%)          │
│                                                         │
│  Behavioral   Consistency Fraud                         │
│  Engine       Validator   Detector                      │
│  (15%)        (5%)        (multiplier)                 │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
              Hybrid Weighted Score (0-1)
                           │
                           ▼
           Heap-Based Top-100 Selection  O(n log k)
                           │
                           ▼
         Explainable AI Template Engine
                           │
                           ▼
              submission.csv (100 rows)
    """, language="text")

with tab4:
    st.markdown("### 📋 Submission Preview")

    sub_path = Path("output/submission.csv")
    if sub_path.exists():
        import csv
        with open(sub_path, "r", encoding="utf-8") as f:
            content = f.read()

        st.download_button(
            "⬇️ Download submission.csv",
            data=content,
            file_name="submission.csv",
            mime="text/csv",
            use_container_width=True,
        )

        with open(sub_path, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        st.dataframe(
            [{"Rank": r["rank"], "Candidate ID": r["candidate_id"],
              "Score": r["score"], "Reasoning": r["reasoning"][:100] + "..."}
             for r in rows],
            use_container_width=True,
        )
    else:
        st.info("📋 No submission generated yet. Run the pipeline first.")

# ── Initialize session state ──────────────────────────────────────────────────
if "ranked_rows" not in st.session_state:
    st.session_state["ranked_rows"] = None
if "pipeline_done" not in st.session_state:
    st.session_state["pipeline_done"] = False
