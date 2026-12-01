import re

SKILL_CATALOG = {
    "python", "java", "javascript", "typescript", "sql", "mysql", "postgresql",
    "fastapi", "django", "flask", "react", "selenium", "playwright", "pytest",
    "robot framework", "rest assured", "api testing", "manual testing",
    "automation testing", "jenkins", "docker", "kubernetes", "aws", "azure",
    "git", "linux", "machine learning", "deep learning", "nlp", "pandas",
    "numpy", "pytorch", "tensorflow", "communication", "agile"
}

def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()

def extract_skills(text: str):
    clean = normalize(text)
    return sorted(skill for skill in SKILL_CATALOG if re.search(r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])", clean))

def match_resume_to_job(resume_text: str, job_text: str, required_skills: str = ""):
    resume_skills = set(extract_skills(resume_text))
    job_skills = set(extract_skills(job_text))
    explicit = {x.strip().lower() for x in required_skills.split(",") if x.strip()}
    target = job_skills | explicit
    matched = sorted(resume_skills & target)
    missing = sorted(target - resume_skills)
    score = round((len(matched) / len(target)) * 100, 1) if target else 0.0
    suggestions = []
    if missing:
        suggestions.append("Review these job requirements and build evidence for: " + ", ".join(missing))
    if not re.search(r"\b(project|projects)\b", normalize(resume_text)):
        suggestions.append("Add a Projects section with measurable outcomes and technologies used.")
    if not re.search(r"\b(achievement|achievements|impact|improved|reduced|increased)\b", normalize(resume_text)):
        suggestions.append("Add measurable achievements that explain the result of your work.")
    if not suggestions:
        suggestions.append("Tailor the summary and project bullets to the most relevant requirements in this job description.")
    return score, matched, missing, suggestions
