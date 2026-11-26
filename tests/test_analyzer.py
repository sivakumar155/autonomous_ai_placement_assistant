from placement_assistant.analyzer import detect_skills, detect_domain, analyze_resume

def test_software_skills():
    skills = detect_skills("Built a Python Flask app with SQL and REST API.")
    assert "Python" in skills
    assert "SQL" in skills
    assert "Flask" in skills

def test_ece_domain():
    domain = detect_domain("B.Tech Electronics and Communication. Worked with Verilog and FPGA.")
    assert domain == "ECE"

def test_gap_analysis():
    result = analyze_resume("Python SQL Flask project", "Required Python, SQL, FastAPI and Docker.")
    assert "Python" in result["present"]
    assert "FastAPI" in result["missing"]
