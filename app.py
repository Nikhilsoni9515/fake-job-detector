from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

BASE_DIR = Path(__file__).parent

app = FastAPI(title="Fake Job Posting Detector")
model = joblib.load(BASE_DIR / "model.pkl")  # trained pipeline from the notebook


class Job(BaseModel):
    title: str = ""
    company_profile: str = ""
    description: str = ""
    requirements: str = ""

    employment_type: str = "Unknown"
    required_experience: str = "Unknown"
    required_education: str = "Unknown"

    telecommuting: int = 0
    has_company_logo: int = 0
    has_questions: int = 0


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(job: Job):
    if not job.description.strip():
        return JSONResponse({"error": "Job description is required."}, status_code=400)

    # Same preprocessing as the notebook: combine the text columns into one
    text = f"{job.title} {job.company_profile} {job.description} {job.requirements}"

    row = pd.DataFrame([{
        "text": text,
        "telecommuting": job.telecommuting,
        "has_company_logo": job.has_company_logo,
        "has_questions": job.has_questions,
        "employment_type": job.employment_type or "Unknown",
        "required_experience": job.required_experience or "Unknown",
        "required_education": job.required_education or "Unknown",
    }])

    try:
        fraud_prob = float(model.predict_proba(row)[0][1])
    except Exception as exc:
        return JSONResponse({"error": f"Prediction failed: {exc}"}, status_code=500)

    return {
        "prediction": int(fraud_prob >= 0.5),
        "fraud_probability": fraud_prob,
    }
