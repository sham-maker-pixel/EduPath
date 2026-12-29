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


def _yearly_gross_costs(
    annual_tuition: float,
    annual_living: float,
    degree_years: int,
    annual_tuition_inflation: float,
) -> list[float]:
    return [
        annual_tuition * (1 + annual_tuition_inflation) ** year + annual_living
        for year in range(degree_years)
    ]


def _repayment_principal(
    net_funding_gap: float,
    yearly_gross_costs: list[float],
    annual_interest_rate: float,
    degree_years: int,
    grace_period_months: int,
) -> float:
    if net_funding_gap == 0:
        return 0.0
    total_gross_cost = sum(yearly_gross_costs)
    annual_rate = annual_interest_rate / 100.0
    grace_years = grace_period_months / 12.0
    simple_interest = sum(
        net_funding_gap * (yearly_cost / total_gross_cost)
        * annual_rate * (degree_years - year + grace_years)
        for year, yearly_cost in enumerate(yearly_gross_costs)
    )
    return net_funding_gap + simple_interest


def _post_grad_projection(
    principal: float,
    monthly_emi: float,
    annual_interest_rate: float,
    annual_salary: float,
    years: int = 7,
) -> Dict[str, Any]:
    """Project post-graduation loan amortization and cumulative earnings by year."""
    balance = principal
    monthly_rate = (annual_interest_rate / 100.0) / 12.0
    cumulative_net_earnings = 0.0
    debt_free_year = 0 if balance <= 0 else None
    projection = []

    for year in range(1, years + 1):
        annual_payments = 0.0
        for _ in range(12):
            if balance <= 0:
                break
            interest = balance * monthly_rate
            payment = min(monthly_emi, balance + interest)
            balance = max(0.0, balance + interest - payment)
            annual_payments += payment

        cumulative_net_earnings += annual_salary - annual_payments
        if balance <= 0.005:
            balance = 0.0
            if debt_free_year is None:
                debt_free_year = year
        projection.append({
            "year": year,
            "cumulative_net_earnings": round(cumulative_net_earnings, 2),
            "remaining_loan_balance": round(balance, 2),
            "debt_free": balance == 0,
        })

    return {
        "debt_free_year": debt_free_year,
        "years": projection,
    }


def calculate_education_plan(
    annual_tuition: float,
    annual_living: float,
    annual_family_support: float,
    scholarship_amount: float,
    degree_years: int = 4,
    loan_interest_rate: float = 8.5,
    loan_tenure_years: int = 7,
    expected_starting_salary: float = 600000.0,
    grace_period_months: int = 6,
    annual_tuition_inflation: float = 0.0,
) -> Dict[str, Any]:
    if annual_tuition < 0 or annual_living < 0 or annual_family_support < 0 or scholarship_amount < 0:
        raise ValueError("Costs, support, and scholarship amounts must be non-negative.")
    if degree_years < 1:
        raise ValueError("Degree duration must be at least one year.")
    if loan_interest_rate < 0 or loan_tenure_years < 1:
        raise ValueError("Loan interest rate must be non-negative and tenure must be at least one year.")
    if grace_period_months < 0:
        raise ValueError("Grace period must be non-negative.")
    if annual_tuition_inflation < 0:
        raise ValueError("Annual tuition inflation must be non-negative.")
    if expected_starting_salary < 0:
        raise ValueError("Expected starting salary must be non-negative.")

    yearly_gross_costs = _yearly_gross_costs(
        annual_tuition, annual_living, degree_years, annual_tuition_inflation
    )
    gross_total_cost = sum(yearly_gross_costs)
    total_aid_and_support = (annual_family_support + scholarship_amount) * degree_years
    net_funding_gap = max(0.0, gross_total_cost - total_aid_and_support)

    total_months = loan_tenure_years * 12
    repayment_principal = _repayment_principal(
        net_funding_gap,
        yearly_gross_costs,
        loan_interest_rate,
        degree_years,
        grace_period_months,
    )
    monthly_emi = _monthly_emi(repayment_principal, loan_interest_rate, loan_tenure_years)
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
        "loan_principal_at_repayment": round(repayment_principal, 2),
        "monthly_emi": round(monthly_emi, 2),
        "total_interest_paid": round(total_interest_paid, 2),
        "debt_to_income_ratio": debt_to_income_ratio,
        "affordability": affordability,
        "grace_period_months": grace_period_months,
        "annual_tuition_inflation": annual_tuition_inflation,
        "yearly_breakdown": [
            {
                "year": f"Year {yr}",
                "gross_cost": round(yearly_gross_costs[yr - 1], 2),
                "net_out_of_pocket": round(max(0.0, yearly_gross_costs[yr - 1] - (annual_family_support + scholarship_amount)), 2)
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
    grace_period_months: int = 6,
    annual_tuition_inflation: float = 0.0,
) -> Dict[str, Any]:
    """Compare two college offers using the same cost and loan assumptions."""
    offers = {}
    exact_gaps = {}
    exact_repayment_principals = {}
    exact_emis = {}
    for key, offer in (("A", offer_a), ("B", offer_b)):
        yearly_gross_costs = _yearly_gross_costs(
            offer["annual_tuition"], offer["annual_living"], degree_years, annual_tuition_inflation
        )
        exact_gross_cost = sum(yearly_gross_costs)
        exact_gaps[key] = max(0.0, exact_gross_cost - offer["annual_scholarships"] * degree_years)
        exact_repayment_principals[key] = _repayment_principal(
            exact_gaps[key],
            yearly_gross_costs,
            loan_interest_rate,
            degree_years,
            grace_period_months,
        )
        exact_emis[key] = _monthly_emi(exact_repayment_principals[key], loan_interest_rate, loan_tenure_years)
        financials = calculate_education_plan(
            annual_tuition=offer["annual_tuition"],
            annual_living=offer["annual_living"],
            annual_family_support=0,
            scholarship_amount=offer["annual_scholarships"],
            degree_years=degree_years,
            loan_interest_rate=loan_interest_rate,
            loan_tenure_years=loan_tenure_years,
            expected_starting_salary=offer["expected_starting_salary"],
            grace_period_months=grace_period_months,
            annual_tuition_inflation=annual_tuition_inflation,
        )
        offers[key] = {
            "college_name": offer["college_name"],
            **financials,
            "post_grad_projection": _post_grad_projection(
                principal=exact_repayment_principals[key],
                monthly_emi=exact_emis[key],
                annual_interest_rate=loan_interest_rate,
                annual_salary=offer["expected_starting_salary"],
            ),
        }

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
        "grace_period_months": grace_period_months,
        "annual_tuition_inflation": annual_tuition_inflation,
    }
