"""Transparent agent-style orchestration. Each agent has one focused responsibility."""
from .analyzer import analyze_resume, build_roadmap, make_interview_questions
from .llm import improve_summary

class ResumeAgent:
    def run(self, resume_text, jd_text):
        return analyze_resume(resume_text, jd_text)

class LearningAgent:
    def run(self, analysis):
        return build_roadmap(analysis["missing"], analysis["domain"])

class InterviewAgent:
    def run(self, analysis, jd_text=""):
        target_skills = analysis["jd_skills"] or analysis["resume_skills"]
        return make_interview_questions(analysis["domain"], target_skills, jd_text)

class PlacementOrchestrator:
    def run(self, resume_text, jd_text):
        if not resume_text.strip():
            raise ValueError("Resume text is empty. Upload a readable resume.")
        if not jd_text.strip():
            raise ValueError("Please paste the job description.")
        analysis = ResumeAgent().run(resume_text, jd_text)
        return {
            "analysis": analysis,
            "roadmap": LearningAgent().run(analysis),
            "questions": InterviewAgent().run(analysis, jd_text),
            "ai_summary": improve_summary(analysis, jd_text),
        }
