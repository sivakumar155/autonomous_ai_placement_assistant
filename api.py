from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from placement_assistant.extractors import extract_text
from placement_assistant.agents import PlacementOrchestrator

app = FastAPI(title="Autonomous AI Placement Assistant API", version="1.0.0")

@app.get("/")
def root():
    return {"message": "Autonomous AI Placement Assistant API", "docs": "/docs"}

@app.post("/analyze")
async def analyze(resume: UploadFile = File(...), job_description: str = Form(...)):
    try:
        content = await resume.read()
        text = extract_text(resume.filename or "resume.txt", content)
        result = PlacementOrchestrator().run(text, job_description)
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}")
