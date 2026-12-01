from app.analyzer import extract_skills, match_resume_to_job

def test_extracts_known_skills():
    assert {"python", "sql", "selenium"}.issubset(set(extract_skills("Python, SQL and Selenium automation")))

def test_job_match_identifies_missing_skills():
    score, matched, missing, suggestions = match_resume_to_job(
        "I use Python and SQL in projects.",
        "QA Engineer. Required: Python, Selenium, Jenkins.",
        "Python, Selenium, Jenkins"
    )
    assert "python" in matched
    assert "selenium" in missing
    assert score > 0
    assert suggestions
