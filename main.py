import json
import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from google import genai
from finance_engine import calculate_education_plan, compare_offers

load_dotenv()
app = FastAPI(title="EduPath - Student Education Finance Planner")

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

with open(BASE_DIR / "scholarships.json", "r", encoding="utf-8") as f:
    SCHOLARSHIPS = json.load(f)

class PlanRequest(BaseModel):
    student_name: str = "Student"
    field_of_study: str = "Computer Science"
    student_country: str = "OTHER"
    student_gender: str = "any"
    gpa_percent: float = Field(default=85.0, ge=0, le=100)
    family_income: float = Field(default=35000.0, ge=0)
    annual_tuition: float = Field(default=12000.0, ge=0)
    annual_living: float = Field(default=6000.0, ge=0)
    annual_family_support: float = Field(default=4000.0, ge=0)
    scholarship_amount: float = Field(default=2000.0, ge=0)
    degree_years: int = Field(default=4, ge=1, le=10)
    loan_interest_rate: float = Field(default=8.5, ge=0, le=50)
    loan_tenure_years: int = Field(default=7, ge=1, le=40)
    expected_starting_salary: float = Field(default=45000.0, ge=0)
    grace_period_months: int = Field(default=6, ge=0, le=60)
    annual_tuition_inflation: float = Field(default=0.0, ge=0, le=50)


class CollegeOfferRequest(BaseModel):
    college_name: str = Field(min_length=1, max_length=120)
    annual_tuition: float = Field(ge=0)
    annual_living: float = Field(ge=0)
    annual_scholarships: float = Field(ge=0)
    expected_starting_salary: float = Field(ge=0)


class CompareOffersRequest(BaseModel):
    offer_a: CollegeOfferRequest
    offer_b: CollegeOfferRequest
    degree_years: int = Field(default=4, ge=1, le=10)
    loan_interest_rate: float = Field(default=8.5, ge=0, le=50)
    loan_tenure_years: int = Field(default=7, ge=1, le=40)
    grace_period_months: int = Field(default=6, ge=0, le=60)
    annual_tuition_inflation: float = Field(default=0.0, ge=0, le=50)


class EssayPlanRequest(BaseModel):
    scholarship_name: str = Field(min_length=1, max_length=200)
    field_of_study: str = Field(default="your chosen field", max_length=120)
    summary: str = Field(default="", max_length=1000)
    eligibility_note: str = Field(default="", max_length=1000)


USD_INR_RATE = 83.5


def _matches_scholarship(scholarship: dict, req: PlanRequest) -> bool:
    if scholarship["eligible_countries"] != ["*"] and req.student_country not in scholarship["eligible_countries"]:
        return False
    if "any" not in scholarship["eligible_genders"] and req.student_gender not in scholarship["eligible_genders"]:
        return False
    minimum_gpa = scholarship["min_gpa_percent"]
    if minimum_gpa is not None and req.gpa_percent < minimum_gpa:
        return False
    maximum_income = scholarship["max_family_income"]
    if maximum_income is not None:
        income = req.family_income
        if scholarship["income_currency"] == "INR":
            income *= USD_INR_RATE
        if income > maximum_income:
            return False
    fields = scholarship["fields"]
    if "All" not in fields and req.field_of_study not in fields:
        return False
    return req.field_of_study not in scholarship["field_exclusions"]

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
        grace_period_months=req.grace_period_months,
        annual_tuition_inflation=req.annual_tuition_inflation,
    )

    # 2. Deterministic eligibility filter
    matched = [
        s for s in SCHOLARSHIPS
        if _matches_scholarship(s, req)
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


@app.post("/api/compare")
def compare_college_offers(req: CompareOffersRequest):
    return compare_offers(
        offer_a=req.offer_a.model_dump(),
        offer_b=req.offer_b.model_dump(),
        degree_years=req.degree_years,
        loan_interest_rate=req.loan_interest_rate,
        loan_tenure_years=req.loan_tenure_years,
        grace_period_months=req.grace_period_months,
        annual_tuition_inflation=req.annual_tuition_inflation,
    )


@app.post("/api/essay-plan")
def create_essay_plan(req: EssayPlanRequest):
    return {
        "scholarship_name": req.scholarship_name,
        "outline": [
            {
                "title": "1. Open with a specific moment",
                "prompt": (
                    f"Describe a real experience that shaped your interest in {req.field_of_study}. "
                    "Use one concrete detail, then connect it to the person you hope to become."
                ),
            },
            {
                "title": "2. Show your work and your impact",
                "prompt": (
                    "Choose one project, responsibility, or obstacle. Explain what you did, what changed, "
                    "and what you learned; include measurable details where you can."
                ),
            },
            {
                "title": "3. Connect the award to your next step",
                "prompt": (
                    f"Explain why the {req.scholarship_name} fits your goals, how it would reduce a specific "
                    "education cost, and what you plan to contribute to your community."
                ),
            },
        ],
        "required_documents": [
            "Current transcript or latest academic results",
            "Proof of enrollment or admission, if available",
            "Household income documents requested by the scholarship",
            "One-page activities, work, or service résumé",
            "Recommendation contact details or letter, if required",
        ],
        "eligibility_notes": [note for note in (req.summary, req.eligibility_note) if note],
    }
