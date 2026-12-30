import streamlit as st
from pypdf import PdfReader
from matcher import PRACTICE, analyze, rank_by_mentions

st.set_page_config(page_title="Internship Match Analyzer", page_icon="🎯")
st.markdown(
    """
<div style="background:#1e2a5a;padding:1.8rem;border-radius:18px;
     border-bottom:6px solid #f5b82e;color:#dbe1ff;margin-bottom:1.5rem">
  <h1 style="color:#fff;margin:0;padding:0;font-size:2rem">🎯 Internship Match Analyzer</h1>
  <p style="margin:.6rem 0 0">For Python, AI and ML internships.</p>
</div>
""",
    unsafe_allow_html=True,
)

file = st.file_uploader("Upload your resume (PDF)", type="pdf")
job = st.text_area("Paste the internship description", height=220)

if st.button("Check my match", type="primary"):
    st.session_state.pop("result", None)
    if not file or not job.strip():
        st.warning("Add both your resume and the internship description.")
        st.stop()
    try:
        resume = " ".join(page.extract_text() or "" for page in PdfReader(file).pages)
        if not resume.strip():
            st.error("No text found. Export your resume as a text PDF, not a scanned image.")
            st.stop()
        st.session_state.result = analyze(resume, job)
        st.session_state.job = job
    except Exception:
        st.error("Could not read this. Try another PDF or a longer description.")
        st.stop()

if "result" in st.session_state:
    result, job = st.session_state.result, st.session_state.job
    matched = result["matched"]
    missing = rank_by_mentions(result["missing"], job)
    match_tab, learn_tab, resume_tab = st.tabs(["Match", "Skills to learn", "Improve resume"])

    with match_tab:
        if result["coverage"] is None:
            st.info("No skills from my list were found in this description.")
        else:
            left, right = st.columns(2)
            left.metric("Listed skills found", f"{result['coverage']:.0%}")
            right.metric("Text similarity", f"{result['similarity']:.0%}")
            st.progress(result["coverage"])
        if matched:
            st.success("Found in your resume: " + ", ".join(matched))
        if missing:
            st.warning("Not found: " + ", ".join(missing))

    with learn_tab:
        if not missing:
            st.write("No missing skills from my list.")
        else:
            st.write("Start from the top. These are ordered by how often the description mentions them.")
        for skill in missing:
            with st.expander(skill):
                st.write(PRACTICE.get(skill, f"Learn the basics of {skill} and use it in one small project."))

    with resume_tab:
        have = st.multiselect("Which missing skills do you really have?", missing)
        skills = matched + have
        if skills:
            st.write("Put these near the top of your skills section:")
            st.code("Skills: " + ", ".join(rank_by_mentions(skills, job)), language=None)
        st.write("Describe each project with this pattern, using your real details:")
        st.code("Built [what] using [skills] that [does what]. Result: [real number].", language=None)
        st.write("Keep it to one page and add your GitHub and live app links.")

    st.caption("This compares words. It does not predict whether you will be selected.")
