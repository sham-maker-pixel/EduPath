import json
import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from google import genai
from finance_engine import calculate_education_plan

load_dotenv()
app = FastAPI(title="EduPath - Student Education Finance Planner")

BASE_DIR = Path(__file__).resolve().parent
with open(BASE_DIR / "scholarships.json", "r", encoding="utf-8") as f:
    SCHOLARSHIPS = json.load(f)

class PlanRequest(BaseModel):
    student_name: str = "Student"
    field_of_study: str = "Computer Science"
    gpa_percent: float = 85.0
    family_income: float = 35000.0
    annual_tuition: float = 12000.0
    annual_living: float = 6000.0
    annual_family_support: float = 4000.0
    scholarship_amount: float = 2000.0
    degree_years: int = 4
    loan_interest_rate: float = 8.5
    loan_tenure_years: int = 7
    expected_starting_salary: float = 45000.0

@app.get("/", response_class=HTMLResponse)
def serve_ui():
    return (BASE_DIR / "index.html").read_text(encoding="utf-8")

@app.post("/api/analyze")
def analyze_plan(req: PlanRequest):
    # 1. Deterministic financial math
    financials = calculate_education_plan(
        annual_tuition=req.annual_tuition,
        annual_living=req.annual_living,
        annual_family_support=req.annual_family_support,
        scholarship_amount=req.scholarship_amount,
        degree_years=req.degree_years,
        loan_interest_rate=req.loan_interest_rate,
        loan_tenure_years=req.loan_tenure_years,
        expected_starting_salary=req.expected_starting_salary,
    )

    # 2. Deterministic eligibility filter
    matched = [
        s for s in SCHOLARSHIPS
        if req.gpa_percent >= s["min_gpa_percent"]
        and req.family_income <= s["max_family_income"]
        and (req.field_of_study in s["fields"] or "All" in s["fields"])
    ]

    # 3. Gemini AI personalized action plan (with graceful fallback if API key is unset)
    ai_advice = "Add your GEMINI_API_KEY in .env to generate a custom scholarship essay & financing strategy."
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        try:
            client = genai.Client(api_key=api_key)
            prompt = (
                f"You are an objective student financial aid advisor. "
                f"A high school student studying {req.field_of_study} (GPA: {req.gpa_percent}%) "
                f"has a 4-year net funding gap of ${financials['net_funding_gap']} "
                f"and an estimated monthly loan EMI of ${financials['monthly_emi']} "
                f"({financials['affordability']}). "
                f"Matched scholarships: {[m['name'] for m in matched]}. "
                f"Give 3 concise, practical bullet points on how they can cut their funding gap and win these grants."
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            ai_advice = response.text
        except Exception as e:
            ai_advice = f"AI Advisor temporarily unavailable ({e}). Review your matched scholarships below."

    return {
        "financials": financials,
        "matched_scholarships": matched,
        "ai_advice": ai_advice
    }
