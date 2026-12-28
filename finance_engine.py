from typing import Dict, Any

def calculate_education_plan(
    annual_tuition: float,
    annual_living: float,
    annual_family_support: float,
    scholarship_amount: float,
    degree_years: int = 4,
    loan_interest_rate: float = 8.5,
    loan_tenure_years: int = 7,
    expected_starting_salary: float = 600000.0
) -> Dict[str, Any]:
    gross_total_cost = (annual_tuition + annual_living) * degree_years
    total_aid_and_support = (annual_family_support + scholarship_amount) * degree_years
    net_funding_gap = max(0.0, gross_total_cost - total_aid_and_support)

    # Monthly EMI calculation using standard reducing-balance formula
    monthly_rate = (loan_interest_rate / 100.0) / 12.0
    total_months = loan_tenure_years * 12

    if net_funding_gap == 0:
        monthly_emi = 0.0
        total_repayment = 0.0
    elif monthly_rate == 0:
        monthly_emi = net_funding_gap / total_months
        total_repayment = net_funding_gap
    else:
        factor = (1 + monthly_rate) ** total_months
        monthly_emi = net_funding_gap * (monthly_rate * factor) / (factor - 1)
        total_repayment = monthly_emi * total_months

    total_interest_paid = max(0.0, total_repayment - net_funding_gap)
    annual_emi = monthly_emi * 12
    debt_to_income_ratio = round((annual_emi / expected_starting_salary) * 100, 1) if expected_starting_salary > 0 else 0.0

    # Simple affordability verdict
    if debt_to_income_ratio <= 10:
        affordability = "Low Debt Burden (Healthy)"
    elif debt_to_income_ratio <= 20:
        affordability = "Moderate Debt Burden (Manageable)"
    else:
        affordability = "High Debt Burden (Consider More Aid)"

    return {
        "gross_total_cost": round(gross_total_cost, 2),
        "total_aid_and_support": round(total_aid_and_support, 2),
        "net_funding_gap": round(net_funding_gap, 2),
        "monthly_emi": round(monthly_emi, 2),
        "total_interest_paid": round(total_interest_paid, 2),
        "debt_to_income_ratio": debt_to_income_ratio,
        "affordability": affordability,
        "yearly_breakdown": [
            {
                "year": f"Year {yr}",
                "gross_cost": round(annual_tuition + annual_living, 2),
                "net_out_of_pocket": round(max(0.0, (annual_tuition + annual_living) - (annual_family_support + scholarship_amount)), 2)
            }
            for yr in range(1, degree_years + 1)
        ]
    }
