from typing import Dict, Any


def _monthly_emi(principal: float, annual_interest_rate: float, tenure_years: int) -> float:
    if principal == 0:
        return 0.0
    monthly_rate = (annual_interest_rate / 100.0) / 12.0
    total_months = tenure_years * 12
    if monthly_rate == 0:
        return principal / total_months
    factor = (1 + monthly_rate) ** total_months
    return principal * (monthly_rate * factor) / (factor - 1)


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
    if annual_tuition < 0 or annual_living < 0 or annual_family_support < 0 or scholarship_amount < 0:
        raise ValueError("Costs, support, and scholarship amounts must be non-negative.")
    if degree_years < 1:
        raise ValueError("Degree duration must be at least one year.")
    if loan_interest_rate < 0 or loan_tenure_years < 1:
        raise ValueError("Loan interest rate must be non-negative and tenure must be at least one year.")
    if expected_starting_salary < 0:
        raise ValueError("Expected starting salary must be non-negative.")

    gross_total_cost = (annual_tuition + annual_living) * degree_years
    total_aid_and_support = (annual_family_support + scholarship_amount) * degree_years
    net_funding_gap = max(0.0, gross_total_cost - total_aid_and_support)

    total_months = loan_tenure_years * 12
    monthly_emi = _monthly_emi(net_funding_gap, loan_interest_rate, loan_tenure_years)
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


def compare_offers(
    offer_a: Dict[str, Any],
    offer_b: Dict[str, Any],
    degree_years: int = 4,
    loan_interest_rate: float = 8.5,
    loan_tenure_years: int = 7,
) -> Dict[str, Any]:
    """Compare two college offers using the same cost and loan assumptions."""
    offers = {}
    exact_gaps = {}
    exact_emis = {}
    for key, offer in (("A", offer_a), ("B", offer_b)):
        exact_gross_cost = (offer["annual_tuition"] + offer["annual_living"]) * degree_years
        exact_gaps[key] = max(0.0, exact_gross_cost - offer["annual_scholarships"] * degree_years)
        exact_emis[key] = _monthly_emi(exact_gaps[key], loan_interest_rate, loan_tenure_years)
        financials = calculate_education_plan(
            annual_tuition=offer["annual_tuition"],
            annual_living=offer["annual_living"],
            annual_family_support=0,
            scholarship_amount=offer["annual_scholarships"],
            degree_years=degree_years,
            loan_interest_rate=loan_interest_rate,
            loan_tenure_years=loan_tenure_years,
            expected_starting_salary=offer["expected_starting_salary"],
        )
        offers[key] = {"college_name": offer["college_name"], **financials}

    savings_a_vs_b = exact_gaps["B"] - exact_gaps["A"]
    emi_savings_a_vs_b = exact_emis["B"] - exact_emis["A"]
    if savings_a_vs_b > 0:
        winner = "A"
    elif savings_a_vs_b < 0:
        winner = "B"
    else:
        winner = "tie"

    return {
        "offers": offers,
        "comparison": {
            "winner": winner,
            "net_4_year_savings_a_vs_b": round(savings_a_vs_b, 2),
            "monthly_emi_savings_a_vs_b": round(emi_savings_a_vs_b, 2),
        },
    }
