import re
from collections import Counter
from .knowledge import SKILL_ALIASES, DOMAIN_SKILLS, DOMAIN_HINTS, RESOURCES

def normalize(text: str) -> str:
    return " " + re.sub(r"[^a-z0-9+#./&-]+", " ", text.lower()) + " "

def detect_skills(text: str) -> list[str]:
    haystack = normalize(text)
    found = []
    for skill, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            needle = normalize(alias)
            if needle.strip() and needle in haystack:
                found.append(skill)
                break
    return sorted(set(found))

def detect_domain(resume_text: str, jd_text: str = "") -> str:
    text = normalize(resume_text + " " + jd_text)
    scores = {}
    for domain, hints in DOMAIN_HINTS.items():
        scores[domain] = sum(1 for hint in hints if normalize(hint) in text)
    # Branch-specific skill evidence helps when a resume does not state its branch.
    skills = set(detect_skills(resume_text))
    for domain, domain_skills in DOMAIN_SKILLS.items():
        scores[domain] += sum(1 for skill in domain_skills if skill in skills) * 0.7
    if not scores or max(scores.values()) == 0:
        return "General / Other"
    return max(scores, key=scores.get)

def extract_requirements(jd_text: str, domain: str) -> list[str]:
    found = detect_skills(jd_text)
    # If JD is brief, use the domain's common skill catalogue as contextual suggestions,
    # but keep these separate from explicit requirements in the report.
    if len(found) < 3 and domain in DOMAIN_SKILLS:
        return found
    return found

def analyze_resume(resume_text: str, jd_text: str) -> dict:
    domain = detect_domain(resume_text, jd_text)
    resume_skills = detect_skills(resume_text)
    jd_skills = extract_requirements(jd_text, domain)
    if not jd_skills:
        # Avoid inventing a JD: use skills from the resume and ask user to improve JD.
        jd_skills = []
    present, partial, missing = [], [], []
    resume_norm = normalize(resume_text)
    for skill in jd_skills:
        aliases = SKILL_ALIASES.get(skill, [skill.lower()])
        hits = sum(1 for a in aliases if normalize(a) in resume_norm)
        if skill in resume_skills or hits >= 1:
            present.append(skill)
        else:
            # A small related-keyword heuristic can mark adjacent concepts as partial.
            related = {
                "Machine Learning": ["statistics", "regression", "classification"],
                "Deep Learning": ["neural", "tensorflow", "pytorch"],
                "VLSI": ["digital electronics", "verilog", "vhdl"],
                "Embedded Systems": ["microcontroller", "arduino", "c programming"],
                "Structural Analysis": ["rcc", "staad", "etabs"],
                "Power Systems": ["electrical machines", "power electronics"],
                "CAD": ["autocad", "solidworks", "catia"],
            }.get(skill, [])
            if any(normalize(term) in resume_norm for term in related):
                partial.append(skill)
            else:
                missing.append(skill)

    total = len(jd_skills)
    score = round((len(present) + 0.5 * len(partial)) / total * 100) if total else None
    return {
        "domain": domain,
        "resume_skills": resume_skills,
        "jd_skills": jd_skills,
        "present": present,
        "partial": partial,
        "missing": missing,
        "score": score,
        "total": total,
    }

def build_roadmap(missing: list[str], domain: str, days: int = 30) -> list[dict]:
    if not missing:
        return [{"week": "Week 1", "focus": "Strengthen and revise your matched skills", "tasks": ["Revise fundamentals", "Build or polish one relevant project", "Practice role-specific interview questions"]}]
    chunks = [missing[i::4] for i in range(4)]
    roadmap = []
    for i, skills in enumerate(chunks):
        if not skills:
            continue
        tasks = []
        for skill in skills:
            resource = RESOURCES.get(skill, ("Search NPTEL / official documentation", "https://nptel.ac.in/"))
            tasks.append(f"{skill}: study {resource[0]} — {resource[1]}")
        roadmap.append({"week": f"Week {i+1}", "focus": ", ".join(skills), "tasks": tasks})
    roadmap.append({"week": "Final review", "focus": "Interview and project readiness", "tasks": ["Explain each listed skill with one practical example", "Update resume with truthful evidence", "Complete a timed mock interview"]})
    return roadmap

def make_interview_questions(domain: str, skills: list[str], role_text: str = "") -> dict:
    questions = {
        "Technical fundamentals": [],
        "Project / practical": [],
        "Behavioral / HR": [
            "Tell me about yourself and connect your background to this role.",
            "Describe a challenge you faced in a project and how you solved it.",
            "How do you learn a new tool or technology under a deadline?",
            "Tell me about a time you worked in a team.",
            "Why are you interested in this role and this organization?",
        ],
    }
    for skill in skills[:12]:
        questions["Technical fundamentals"].append(f"Explain {skill} from first principles. Where is it used in this role?")
        questions["Technical fundamentals"].append(f"What are common mistakes or limitations when working with {skill}?")
        questions["Project / practical"].append(f"Describe a practical project where you could use {skill}. What would you build and how would you test it?")
    if not skills:
        questions["Technical fundamentals"] = [
            f"What core concepts should a fresher know for a {domain} role?",
            "Walk through one technical concept you have learned recently.",
        ]
        questions["Project / practical"] = [
            "Explain your strongest academic project, your exact contribution, and how you validated the result."
        ]
    return questions
