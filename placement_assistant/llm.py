import os
from dotenv import load_dotenv
load_dotenv()

def gemini_available() -> bool:
    return bool(os.getenv("GEMINI_API_KEY", "").strip())

def ask_gemini(prompt: str) -> str | None:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    try:
        import google.generativeai as genai
        genai.configure(api_key=key)
        model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        return getattr(response, "text", None)
    except Exception as exc:
        return f"Gemini unavailable; local analysis is shown instead. Details: {exc}"

def improve_summary(analysis: dict, jd: str) -> str | None:
    prompt = f"""
You are a careful career coach. Give a concise, realistic placement analysis.
Do not invent skills or claim that the student has experience not present in the resume.
Domain: {analysis['domain']}
Resume skills: {analysis['resume_skills']}
JD skills: {analysis['jd_skills']}
Present: {analysis['present']}
Partial: {analysis['partial']}
Missing: {analysis['missing']}
Job description: {jd[:5000]}
Write: (1) fit summary, (2) top 3 priorities, (3) one honest resume improvement.
"""
    return ask_gemini(prompt)
