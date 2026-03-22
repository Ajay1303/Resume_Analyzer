"""
Streamlit UI — AI Resume Analyzer & Matcher
Clean, beginner-friendly interface
"""
import streamlit as st
import requests

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Resume Analyzer",
    page_icon="📄",
    layout="centered"
)

BACKEND_URL = "http://localhost:8000/api"

# ── Clean CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Import Google Font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif; }

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }

/* Page background */
.stApp { background-color: #f8fafc; }

/* Top header bar */
.top-bar {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    padding: 28px 32px;
    border-radius: 16px;
    margin-bottom: 28px;
    text-align: center;
    color: white;
}
.top-bar h1 { font-size: 28px; font-weight: 700; margin: 0 0 6px 0; }
.top-bar p  { font-size: 14px; opacity: 0.85; margin: 0; }

/* White cards */
.card {
    background: white;
    border-radius: 12px;
    padding: 24px;
    margin: 12px 0;
    border: 1px solid #e2e8f0;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}

/* Section title inside card */
.card-title {
    font-size: 15px;
    font-weight: 600;
    color: #1e293b;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* Score circles */
.scores-row {
    display: flex;
    gap: 12px;
    margin: 16px 0;
}
.score-box {
    flex: 1;
    background: white;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
    padding: 18px 12px;
    text-align: center;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
.score-number {
    font-size: 40px;
    font-weight: 800;
    line-height: 1;
    margin-bottom: 4px;
}
.score-name {
    font-size: 11px;
    color: #64748b;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.score-green  { color: #22c55e; }
.score-yellow { color: #f59e0b; }
.score-red    { color: #ef4444; }
.score-blue   { color: #6366f1; }
.score-purple { color: #8b5cf6; }

/* Step badge */
.step-label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #6366f1;
    margin-bottom: 6px;
}

/* Info row (name, email, phone) */
.info-row {
    display: flex;
    flex-direction: column;
    gap: 8px;
}
.info-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 14px;
    background: #f8fafc;
    border-radius: 8px;
    border: 1px solid #e2e8f0;
    font-size: 14px;
    color: #334155;
}
.info-label {
    font-weight: 600;
    color: #64748b;
    font-size: 12px;
    min-width: 50px;
}

/* Skill chips */
.skills-wrap { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }
.skill-chip {
    background: #eff6ff;
    color: #3b82f6;
    border: 1px solid #bfdbfe;
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 500;
    font-family: monospace;
}

/* Strength / weakness / suggestion items */
.list-item {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 8px 0;
    border-bottom: 1px solid #f1f5f9;
    font-size: 14px;
    color: #334155;
    line-height: 1.5;
}
.list-item:last-child { border-bottom: none; }
.list-icon { font-size: 16px; margin-top: 1px; flex-shrink: 0; }

/* Match score bar */
.match-bar-bg {
    background: #f1f5f9;
    border-radius: 99px;
    height: 12px;
    margin: 10px 0 4px 0;
    overflow: hidden;
}
.match-bar-fill {
    height: 100%;
    border-radius: 99px;
    transition: width 0.5s ease;
}

/* Matched / missing skill chips */
.chip-matched {
    background: #f0fdf4; color: #16a34a;
    border: 1px solid #bbf7d0;
    border-radius: 20px; padding: 4px 12px;
    font-size: 12px; font-weight: 500;
    display: inline-block; margin: 3px;
    font-family: monospace;
}
.chip-missing {
    background: #fef2f2; color: #dc2626;
    border: 1px solid #fecaca;
    border-radius: 20px; padding: 4px 12px;
    font-size: 12px; font-weight: 500;
    display: inline-block; margin: 3px;
    font-family: monospace;
}

/* AI feedback box */
.ai-box {
    background: linear-gradient(135deg, #f5f3ff 0%, #ede9fe 100%);
    border: 1px solid #c4b5fd;
    border-left: 4px solid #7c3aed;
    border-radius: 10px;
    padding: 18px 20px;
    font-size: 14px;
    color: #3b1d8a;
    line-height: 1.8;
    white-space: pre-wrap;
}

/* Divider */
.my-divider {
    border: none;
    border-top: 1px solid #e2e8f0;
    margin: 24px 0;
}

/* How it works steps */
.how-step {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 10px 0;
}
.step-num {
    width: 32px; height: 32px;
    background: #6366f1;
    color: white;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 700;
    flex-shrink: 0;
}
.step-text { font-size: 14px; color: #334155; }

/* Tip box */
.tip-box {
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-radius: 10px;
    padding: 14px 16px;
    font-size: 13px;
    color: #92400e;
    margin-top: 8px;
}
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "result"      not in st.session_state: st.session_state.result      = None
if "resume_text" not in st.session_state: st.session_state.resume_text = ""


def score_color(s):
    if s >= 70: return "score-green"
    if s >= 45: return "score-yellow"
    return "score-red"


# ═════════════════════════════════════════════════════════════════
# HEADER
# ═════════════════════════════════════════════════════════════════
st.markdown("""
<div class="top-bar">
    <h1>📄 AI Resume Analyzer</h1>
    <p>Upload your resume · Get instant feedback · Match to any job</p>
</div>
""", unsafe_allow_html=True)

# ═════════════════════════════════════════════════════════════════
# TABS
# ═════════════════════════════════════════════════════════════════
tab_analyze, tab_match, tab_howto = st.tabs([
    "📊  Analyze Resume",
    "🎯  Job Match",
    "❓  How It Works"
])


# ═════════════════════════════════════════════════════════════════
# TAB 1 — ANALYZE
# ═════════════════════════════════════════════════════════════════
with tab_analyze:

    st.markdown('<div class="step-label">Step 1 — Upload your resume</div>',
                unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Drop your PDF or DOCX resume here",
        type=["pdf", "docx"],
        help="Max file size: 5 MB"
    )

    st.markdown("""
    <div class="tip-box">
    💡 <b>Tip:</b> Make sure your resume has clear section headers like
    <i>Experience, Education, Skills</i> for best results.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")
    analyze_btn = st.button("🔍 Analyze My Resume", type="primary",
                             use_container_width=True,
                             disabled=uploaded is None)

    # ── Run analysis ──────────────────────────────────────────────
    if analyze_btn and uploaded:
        with st.spinner("Reading and analyzing your resume..."):
            try:
                resp = requests.post(
                    f"{BACKEND_URL}/upload",
                    files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)},
                    timeout=60
                )
                if resp.status_code == 200:
                    st.session_state.result = resp.json()
                    # Build a text summary for the Match tab
                    d = st.session_state.result
                    st.session_state.resume_text = (
                        f"Name: {d['name']}\n"
                        f"Email: {d['email']}\n"
                        f"Skills: {', '.join(d['skills'])}\n"
                        f"Education: {'; '.join(d['education'])}\n"
                        f"Experience: {'; '.join(d['experience'])}\n"
                    )
                    st.success("✅ Done! Your results are below.")
                else:
                    st.error(f"❌ {resp.json().get('detail', 'Something went wrong.')}")
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot reach the backend. Is FastAPI running on port 8000?")
            except Exception as e:
                st.error(f"Unexpected error: {e}")

    # ── Show results ──────────────────────────────────────────────
    if st.session_state.result:
        d = st.session_state.result
        st.markdown('<hr class="my-divider">', unsafe_allow_html=True)

        # ── Scores row ────────────────────────────────────────────
        c1, c2, c3, c4 = st.columns(4)
        tiles = [
            (d['score'],     "Resume Score",  score_color(d['score'])),
            (d['ats_score'], "ATS Score",     score_color(d['ats_score'])),
            (len(d['skills']),"Skills Found", "score-blue"),
            (d['word_count'], "Words",        "score-purple"),
        ]
        for col, (val, label, cls) in zip([c1, c2, c3, c4], tiles):
            with col:
                st.markdown(f"""
                <div class="score-box">
                    <div class="score-number {cls}">{val}</div>
                    <div class="score-name">{label}</div>
                </div>""", unsafe_allow_html=True)

        st.markdown("")

        # ── Contact info ──────────────────────────────────────────
        st.markdown("""<div class="card">
            <div class="card-title">👤 Contact Information</div>
            <div class="info-row">""", unsafe_allow_html=True)
        for icon, label, val in [
            ("👤", "Name",  d['name']),
            ("✉️", "Email", d['email']),
            ("📞", "Phone", d['phone']),
        ]:
            st.markdown(f"""
            <div class="info-item">
                <span>{icon}</span>
                <span class="info-label">{label}</span>
                <span>{val}</span>
            </div>""", unsafe_allow_html=True)
        st.markdown("</div></div>", unsafe_allow_html=True)

        # ── Skills ────────────────────────────────────────────────
        st.markdown('<div class="card"><div class="card-title">🛠️ Detected Skills</div>',
                    unsafe_allow_html=True)
        if d['skills']:
            chips = "".join(f'<span class="skill-chip">{s}</span>' for s in d['skills'])
            st.markdown(f'<div class="skills-wrap">{chips}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<p style="color:#94a3b8;font-size:14px;">No skills detected — add a Skills section.</p>',
                        unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # ── Strengths & Weaknesses ────────────────────────────────
        col_l, col_r = st.columns(2)

        with col_l:
            st.markdown('<div class="card"><div class="card-title">✅ Strengths</div>',
                        unsafe_allow_html=True)
            for item in d['strengths']:
                st.markdown(f"""
                <div class="list-item">
                    <span class="list-icon">✅</span>
                    <span>{item}</span>
                </div>""", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with col_r:
            st.markdown('<div class="card"><div class="card-title">⚠️ Weaknesses</div>',
                        unsafe_allow_html=True)
            for item in d['weaknesses']:
                st.markdown(f"""
                <div class="list-item">
                    <span class="list-icon">⚠️</span>
                    <span>{item}</span>
                </div>""", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # ── Suggestions ───────────────────────────────────────────
        st.markdown('<div class="card"><div class="card-title">💡 How to Improve Your Resume</div>',
                    unsafe_allow_html=True)
        for i, s in enumerate(d['suggestions'], 1):
            st.markdown(f"""
            <div class="list-item">
                <span class="list-icon" style="color:#6366f1;font-weight:700">{i}.</span>
                <span>{s}</span>
            </div>""", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # ── Education & Experience ────────────────────────────────
        col_e, col_x = st.columns(2)

        with col_e:
            st.markdown('<div class="card"><div class="card-title">🎓 Education</div>',
                        unsafe_allow_html=True)
            for item in d['education']:
                st.markdown(f"""
                <div class="list-item">
                    <span class="list-icon">🎓</span>
                    <span>{item}</span>
                </div>""", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with col_x:
            st.markdown('<div class="card"><div class="card-title">💼 Experience</div>',
                        unsafe_allow_html=True)
            for item in d['experience']:
                st.markdown(f"""
                <div class="list-item">
                    <span class="list-icon">💼</span>
                    <span>{item}</span>
                </div>""", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # ── Reset button ──────────────────────────────────────────
        st.markdown("")
        if st.button("🔄 Analyze Another Resume", use_container_width=True):
            st.session_state.result = None
            st.session_state.resume_text = ""
            st.rerun()


# ═════════════════════════════════════════════════════════════════
# TAB 2 — JOB MATCH
# ═════════════════════════════════════════════════════════════════
with tab_match:

    st.markdown('<div class="step-label">Step 2 — Paste your resume text & job description</div>',
                unsafe_allow_html=True)

    st.markdown("""
    <div class="tip-box">
    💡 <b>Tip:</b> Analyze your resume in the first tab — it will auto-fill the resume text here!
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**📄 Your Resume Text**")
        resume_txt = st.text_area(
            "resume",
            value=st.session_state.resume_text,
            height=250,
            placeholder="Paste your resume text here\n\nor analyze your resume in Tab 1 first —\nit will auto-fill this box!",
            label_visibility="collapsed"
        )

    with col_b:
        st.markdown("**📋 Job Description**")
        jd_txt = st.text_area(
            "jd",
            height=250,
            placeholder="Paste the job description here...\n\nExample:\nWe are looking for a Python developer\nwith experience in FastAPI, Docker,\nAWS, PostgreSQL, and REST APIs...",
            label_visibility="collapsed"
        )

    st.markdown("")
    match_btn = st.button("🎯 Check My Match Score", type="primary",
                           use_container_width=True)

    if match_btn:
        if not resume_txt.strip():
            st.warning("⚠️ Please add your resume text (or analyze your resume in Tab 1 first).")
        elif not jd_txt.strip():
            st.warning("⚠️ Please paste a job description.")
        else:
            with st.spinner("Calculating your match score..."):
                try:
                    resp = requests.post(
                        f"{BACKEND_URL}/match",
                        json={"resume_text": resume_txt, "job_description": jd_txt},
                        timeout=60
                    )
                    if resp.status_code == 200:
                        r = resp.json()
                        score = r['match_score']

                        st.markdown('<hr class="my-divider">', unsafe_allow_html=True)

                        # ── Big match score ───────────────────────────────────
                        color = "#22c55e" if score >= 70 else "#f59e0b" if score >= 45 else "#ef4444"
                        label = "🎉 Excellent Match!" if score >= 70 else "👍 Good Match" if score >= 45 else "⚠️ Low Match"

                        st.markdown(f"""
                        <div class="card" style="text-align:center;padding:28px">
                            <div style="font-size:64px;font-weight:900;color:{color};line-height:1">{score}%</div>
                            <div style="font-size:18px;font-weight:600;color:#1e293b;margin-top:8px">{label}</div>
                            <div class="match-bar-bg" style="max-width:320px;margin:16px auto 4px auto">
                                <div class="match-bar-fill" style="width:{score}%;background:{color}"></div>
                            </div>
                            <div style="font-size:12px;color:#94a3b8">Semantic similarity with this job description</div>
                        </div>
                        """, unsafe_allow_html=True)

                        # ── Matched & Missing skills ──────────────────────────
                        col_m, col_x = st.columns(2)

                        with col_m:
                            st.markdown('<div class="card"><div class="card-title">✅ Skills You Have</div>',
                                        unsafe_allow_html=True)
                            if r['matched_skills']:
                                chips = "".join(
                                    f'<span class="chip-matched">{s}</span>'
                                    for s in r['matched_skills']
                                )
                                st.markdown(chips, unsafe_allow_html=True)
                            else:
                                st.markdown('<p style="color:#94a3b8;font-size:14px;">No matching skills found</p>',
                                            unsafe_allow_html=True)
                            st.markdown('</div>', unsafe_allow_html=True)

                        with col_x:
                            st.markdown('<div class="card"><div class="card-title">❌ Skills to Add</div>',
                                        unsafe_allow_html=True)
                            if r['missing_skills']:
                                chips = "".join(
                                    f'<span class="chip-missing">{s}</span>'
                                    for s in r['missing_skills']
                                )
                                st.markdown(chips, unsafe_allow_html=True)
                            else:
                                st.markdown('<p style="color:#22c55e;font-size:14px;">🎉 No missing skills!</p>',
                                            unsafe_allow_html=True)
                            st.markdown('</div>', unsafe_allow_html=True)

                        # ── Suggestions ───────────────────────────────────────
                        st.markdown('<div class="card"><div class="card-title">💡 How to Improve Your Match</div>',
                                    unsafe_allow_html=True)
                        for i, s in enumerate(r['suggestions'], 1):
                            st.markdown(f"""
                            <div class="list-item">
                                <span class="list-icon" style="color:#6366f1;font-weight:700">{i}.</span>
                                <span>{s}</span>
                            </div>""", unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)

                        # ── AI Coach Feedback ─────────────────────────────────
                        if r.get('llm_feedback'):
                            st.markdown('<div class="card"><div class="card-title">🤖 AI Career Coach Says...</div>',
                                        unsafe_allow_html=True)
                            st.markdown(
                                f'<div class="ai-box">{r["llm_feedback"]}</div>',
                                unsafe_allow_html=True
                            )
                            st.markdown('</div>', unsafe_allow_html=True)

                    else:
                        st.error(f"❌ {resp.json().get('detail', 'Something went wrong.')}")

                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot reach the backend. Is FastAPI running on port 8000?")
                except Exception as e:
                    st.error(f"Unexpected error: {e}")


# ═════════════════════════════════════════════════════════════════
# TAB 3 — HOW IT WORKS
# ═════════════════════════════════════════════════════════════════
with tab_howto:

    st.markdown('<div class="card"><div class="card-title">📖 How to Use This Tool</div>',
                unsafe_allow_html=True)
    steps = [
        ("Upload your resume",        "Click 'Analyze Resume' tab → upload PDF or DOCX file"),
        ("Get your scores",           "See your Resume Score (quality) and ATS Score (machine readability)"),
        ("Read the feedback",         "Check your strengths, weaknesses, and improvement suggestions"),
        ("Match to a job",            "Go to 'Job Match' tab → paste any job description"),
        ("See your fit",              "Get a % match score, matched skills, and missing skills"),
        ("Read AI coach feedback",    "Get specific advice from Groq Llama 3 AI on how to tailor your resume"),
    ]
    for i, (title, desc) in enumerate(steps, 1):
        st.markdown(f"""
        <div class="how-step">
            <div class="step-num">{i}</div>
            <div class="step-text"><b>{title}</b> — {desc}</div>
        </div>""", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card"><div class="card-title">📊 What the Scores Mean</div>',
                unsafe_allow_html=True)
    score_info = [
        ("🟢 70–100", "Excellent",  "Strong resume, ready to apply"),
        ("🟡 45–69",  "Good",       "Decent resume, minor improvements needed"),
        ("🔴  0–44",  "Needs Work", "Significant improvements required"),
    ]
    for badge, label, desc in score_info:
        st.markdown(f"""
        <div class="list-item">
            <span style="font-size:14px;min-width:80px">{badge}</span>
            <span><b>{label}</b> — {desc}</span>
        </div>""", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card"><div class="card-title">🤖 Tech Behind the Tool</div>',
                unsafe_allow_html=True)
    tech = [
        ("📄 File Parsing",    "PyMuPDF + python-docx — reads PDF and Word files"),
        ("🔍 Info Extraction", "Regex + keyword matching — finds name, email, phone, skills"),
        ("📊 Resume Scoring",  "Rule-based scoring across 6 quality dimensions"),
        ("🧮 ATS Scoring",     "Keyword density + section structure analysis"),
        ("🧠 Job Matching",    "MiniLM sentence embeddings + cosine similarity"),
        ("🤖 AI Feedback",     "Groq Llama 3 70B — free, fast career coaching"),
    ]
    for icon_label, desc in tech:
        st.markdown(f"""
        <div class="list-item">
            <span class="list-icon">⚡</span>
            <span><b>{icon_label}</b> — {desc}</span>
        </div>""", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="tip-box">
    🔒 <b>Privacy:</b> Your resume is processed locally on your machine.
    Files are deleted immediately after analysis. Nothing is stored or sent anywhere except to Groq for AI feedback.
    </div>
    """, unsafe_allow_html=True)
