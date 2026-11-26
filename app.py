import streamlit as st
import pandas as pd
from placement_assistant.extractors import extract_text
from placement_assistant.agents import PlacementOrchestrator
from placement_assistant.knowledge import DOMAIN_SKILLS, RESOURCES

st.set_page_config(page_title="Autonomous AI Placement Assistant", page_icon="🎯", layout="wide")
st.title("🎯 Autonomous AI Placement Assistant")
st.caption("One placement preparation workspace for Software, ECE, Mechanical, Civil, EEE and other branches.")

with st.sidebar:
    st.header("How it works")
    st.write("Upload a resume, paste a job description, and generate a role-specific preparation report.")
    st.info("Supports PDF, DOCX and TXT resumes. Scanned image-only PDFs may need OCR.")
    st.caption("Optional Gemini key enables an additional AI-written summary. Local analysis works without it.")

left, right = st.columns([1, 1])
with left:
    uploaded = st.file_uploader("Upload your resume", type=["pdf", "docx", "txt"])
with right:
    st.markdown("**Supported backgrounds**")
    st.write("Software / IT · ECE · Mechanical · Civil · EEE · General / Other")

jd = st.text_area("Paste the complete job description", height=220, placeholder="Paste responsibilities, required skills, qualifications and preferred skills here...")
role_label = st.text_input("Optional target role / company", placeholder="e.g. Graduate Engineer Trainee – ECE")
analyze = st.button("Analyze resume and prepare my placement plan", type="primary", use_container_width=True)

if analyze:
    if not uploaded:
        st.error("Please upload a resume first.")
    elif not jd.strip():
        st.error("Please paste a job description.")
    else:
        try:
            resume_text = extract_text(uploaded.name, uploaded.getvalue())
            if len(resume_text.strip()) < 40:
                st.error("Very little text could be extracted. If this is a scanned PDF, use a text-based PDF or OCR it first.")
            else:
                with st.spinner("Running resume, job, skill-gap, learning and interview agents..."):
                    result = PlacementOrchestrator().run(resume_text, jd)
                a = result["analysis"]
                st.success("Analysis completed.")
                st.subheader("Placement overview")
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Detected domain", a["domain"])
                c2.metric("Matched skills", len(a["present"]))
                c3.metric("Skill gaps", len(a["missing"]) + len(a["partial"]))
                c4.metric("Estimated match", f"{a['score']}%" if a["score"] is not None else "Not enough JD skills")
                st.caption("The match estimate is a simple keyword-based indicator, not a hiring probability or an assessment of your full ability.")

                tabs = st.tabs(["Skill gap", "Learning roadmap", "Interview questions", "Resume insights"])
                with tabs[0]:
                    st.markdown("**Present in resume**")
                    st.write(", ".join(a["present"]) if a["present"] else "No explicit matched skills found.")
                    st.markdown("**Partially evidenced**")
                    st.write(", ".join(a["partial"]) if a["partial"] else "None detected.")
                    st.markdown("**Missing from resume (or not detected)**")
                    st.write(", ".join(a["missing"]) if a["missing"] else "No missing JD skills detected.")
                    if a["jd_skills"]:
                        df = pd.DataFrame([
                            {"Skill": s, "Status": "Present" if s in a["present"] else "Partial" if s in a["partial"] else "Missing"}
                            for s in a["jd_skills"]
                        ])
                        st.dataframe(df, use_container_width=True, hide_index=True)
                    else:
                        st.warning("No known skills were detected in the job description. Add a more detailed JD or extend the skill dictionary.")
                with tabs[1]:
                    st.subheader("Suggested 30-day plan")
                    for week in result["roadmap"]:
                        with st.expander(f"{week['week']} — {week['focus']}", expanded=True):
                            for task in week["tasks"]:
                                st.markdown(f"- {task}")
                    st.markdown("**Domain skill catalogue**")
                    st.write(", ".join(DOMAIN_SKILLS.get(a["domain"], a["resume_skills"][:15])) or "General transferable skills")
                with tabs[2]:
                    for category, questions in result["questions"].items():
                        st.markdown(f"**{category}**")
                        for i, q in enumerate(questions, 1):
                            st.write(f"{i}. {q}")
                    st.download_button("Download interview questions", "\n".join(
                        f"{cat}\n" + "\n".join(f"- {q}" for q in qs) for cat, qs in result["questions"].items()
                    ), file_name="placement_interview_questions.txt")
                with tabs[3]:
                    st.markdown("**Detected resume skills**")
                    st.write(", ".join(a["resume_skills"]) if a["resume_skills"] else "No skills detected.")
                    if result["ai_summary"]:
                        st.markdown("**AI career-coach summary**")
                        st.write(result["ai_summary"])
                    st.markdown("**Resume improvement checklist**")
                    st.write("- Use measurable project outcomes where truthful.\n- Add tools and technologies actually used.\n- Tailor project bullets to the job description.\n- Do not add skills only because the JD mentions them.")
                report = f"""AUTONOMOUS AI PLACEMENT ASSISTANT REPORT
Target role: {role_label or 'Not specified'}
Detected domain: {a['domain']}
Estimated match: {a['score']}%
Resume skills: {', '.join(a['resume_skills'])}
JD skills: {', '.join(a['jd_skills'])}
Present: {', '.join(a['present'])}
Partial: {', '.join(a['partial'])}
Missing: {', '.join(a['missing'])}
"""
                st.download_button("Download analysis summary", report, file_name="placement_analysis.txt")
        except Exception as e:
            st.exception(e)

st.divider()
st.caption("Built with Python, Streamlit, FastAPI and a modular agent workflow. Review all AI-generated suggestions before using them.")
