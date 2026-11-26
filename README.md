# Autonomous AI Placement Assistant

A multi-domain placement preparation assistant for **Software/IT, ECE, Mechanical, Civil, EEE**, and other branches.

It accepts PDF, DOCX, or TXT resumes plus a job description and produces:
- Resume text extraction and branch/domain detection
- Skills and keyword extraction
- Job-description requirement extraction
- Evidence-based skill gap analysis (present / partial / missing)
- Role-specific learning roadmap and curated resource links
- Customized technical and HR interview questions
- A readiness estimate with transparent scoring
- Optional Gemini-powered analysis (works without an API key using local rule-based analysis)

## Important
This is a student project starter that runs locally. Its readiness score is an estimate, not a hiring prediction. Resume parsing and skill matching can miss context; always review the output. Do not upload sensitive personal information to an external LLM unless you are comfortable with that provider's data policy.

## 1. Setup

Python 3.10+ recommended.

```bash
# Extract the ZIP, then enter the project folder
cd autonomous_ai_placement_assistant

python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## 2. Run the Streamlit app

```bash
streamlit run app.py
```

Open the local URL shown in the terminal (usually http://localhost:8501).

## 3. Optional Gemini integration

Copy `.env.example` to `.env` and add your Gemini API key:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.0-flash
```

Without a key, the application still works using its local analysis pipeline. Gemini is used to improve summaries and question generation; the deterministic skill-gap engine remains available.

## 4. Run the FastAPI backend

```bash
uvicorn api:app --reload
```

API docs: http://127.0.0.1:8000/docs

Main endpoint:
- `POST /analyze` — multipart fields `resume` (file) and `job_description` (text)

## 5. Supported domains

- Software / IT: Python, Java, C++, SQL, DSA, APIs, web development, cloud, testing, AI/ML
- ECE: digital electronics, analog circuits, VLSI, Verilog, FPGA, embedded systems, microcontrollers, communication
- Mechanical: CAD, SolidWorks, AutoCAD, manufacturing, thermodynamics, fluid mechanics, CNC, GD&T
- Civil: AutoCAD, STAAD.Pro, ETABS, Revit, surveying, estimation, RCC, structural analysis
- EEE: power systems, machines, power electronics, PLC, SCADA, MATLAB, protection, electrical design
- General: communication, teamwork, problem solving, Excel, project management

The app can also analyze other branches using skills detected in the job description and resume. Add more terms in `placement_assistant/knowledge.py` to extend domain coverage.

## 6. Project structure

```text
autonomous_ai_placement_assistant/
├── app.py
├── api.py
├── requirements.txt
├── .env.example
├── placement_assistant/
│   ├── __init__.py
│   ├── agents.py
│   ├── analyzer.py
│   ├── extractors.py
│   ├── knowledge.py
│   └── llm.py
└── tests/
    └── test_analyzer.py
```

## 7. How the workflow works

1. Resume Agent extracts text and detects likely domain.
2. Job Agent extracts required skills and role context.
3. Gap Agent compares the two skill sets and marks each as present, partial, or missing.
4. Learning Agent maps gaps to resources and a suggested plan.
5. Interview Agent creates questions based on the role and missing skills.
6. Report Agent combines the outputs into a dashboard.

This is a modular agent-style workflow. It is intentionally transparent and locally runnable; LangGraph can be added later if you want a graph-orchestrated version.

## 8. Troubleshooting

- If PDF extraction is blank, try a text-based PDF. Scanned PDFs need OCR, which is not included in this starter.
- If DOCX parsing fails, check that the file is a valid Word document.
- If Gemini returns an error, remove the API key to use local mode, or verify the key/model name.
- If a skill is not recognized, add its aliases to `placement_assistant/knowledge.py`.

## 9. Suggested next improvements

- Add OCR for scanned resumes.
- Add user login and saved analysis history.
- Add a vector database for retrieving course content from a curated knowledge base.
- Add an interactive mock interviewer with speech input/output.
- Add LangGraph for explicit stateful agent orchestration.
- Add deployment with Docker and a cloud host.
