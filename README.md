# EduPath — Student Education Finance & Scholarship Planner

**Cosmo Hacks 2026 Submission • Middle/High School Division (Ages 13–18)**  
*Also eligible for the GradBuddy Best High School Project track.*

## The Problem
High school students often choose colleges and degrees based only on sticker tuition—missing hidden hostel/living costs, scholarship opportunities, and how long it takes to pay back student loans after graduation.

## What EduPath Does
- **True 4-Year Net Cost & Loan ROI Calculator:** Uses deterministic Python math to compute total degree cost, net funding gap, monthly loan EMI, and debt-to-income ratio without AI math hallucinations.
- **Scholarship Eligibility Matcher:** Filters verified high-school-to-college scholarships by GPA, family income, and intended major.
- **Interactive "What-If" Simulator:** Lets students adjust tuition, living costs, and scholarship sliders to see how extra aid lowers their debt burden in real time.
- **Side-by-Side College Offer Comparator:** Compares two offers' four-year gross cost, net funding gap, loan EMI, interest, and debt-to-income ratio, with USD/INR display and offline browser calculations.
- **AI Financial Aid Strategy:** Uses **Gemini 2.5 Flash** to generate practical, personalized action steps and scholarship essay tips.

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn, Pydantic
- **AI:** Google Gemini API (`gemini-2.5-flash`)
- **Frontend:** HTML5, Tailwind CSS, Chart.js

## How to Run Locally
1. Clone this repository:
   ```bash
   git clone https://github.com
   cd edupath-planner
