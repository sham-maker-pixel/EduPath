import unittest

from finance_engine import calculate_education_plan, compare_offers


class CompareOffersTests(unittest.TestCase):
    def setUp(self):
        self.offer_a = {
            "college_name": "Public University",
            "annual_tuition": 10000,
            "annual_living": 5000,
            "annual_scholarships": 2500,
            "expected_starting_salary": 50000,
        }
        self.offer_b = {
            "college_name": "Private College",
            "annual_tuition": 15000,
            "annual_living": 5000,
            "annual_scholarships": 0,
            "expected_starting_salary": 60000,
        }

    def test_returns_four_year_costs_and_exact_savings_differences(self):
        result = compare_offers(self.offer_a, self.offer_b)

        self.assertEqual(result["offers"]["A"]["gross_total_cost"], 60000)
        self.assertEqual(result["offers"]["A"]["net_funding_gap"], 50000)
        self.assertEqual(result["offers"]["A"]["debt_to_income_ratio"], 23.8)
        self.assertEqual(result["offers"]["B"]["net_funding_gap"], 80000)
        self.assertEqual(result["comparison"]["winner"], "A")
        self.assertEqual(result["comparison"]["net_4_year_savings_a_vs_b"], 30000)
        self.assertEqual(result["comparison"]["monthly_emi_savings_a_vs_b"], 596.24)

    def test_equal_funding_gaps_are_reported_as_a_tie(self):
        self.offer_b.update(annual_tuition=10000, annual_living=5000, annual_scholarships=2500)

        result = compare_offers(self.offer_a, self.offer_b)

        self.assertEqual(result["comparison"]["winner"], "tie")
        self.assertEqual(result["comparison"]["net_4_year_savings_a_vs_b"], 0)
        self.assertEqual(result["comparison"]["monthly_emi_savings_a_vs_b"], 0)

    def test_savings_use_unrounded_offer_values(self):
        self.offer_a.update(annual_tuition=1.0015, annual_living=0, annual_scholarships=0)
        self.offer_b.update(annual_tuition=1.0035, annual_living=0, annual_scholarships=0)

        result = compare_offers(self.offer_a, self.offer_b)

        self.assertEqual(result["offers"]["A"]["net_funding_gap"], 4.01)
        self.assertEqual(result["offers"]["B"]["net_funding_gap"], 4.01)
        self.assertEqual(result["comparison"]["net_4_year_savings_a_vs_b"], 0.01)
        self.assertEqual(result["comparison"]["winner"], "A")

    def test_projection_tracks_seven_year_payoff_and_cumulative_net_earnings(self):
        result = compare_offers(self.offer_a, self.offer_b)
        projection = result["offers"]["A"]["post_grad_projection"]

        self.assertEqual(len(projection["years"]), 7)
        self.assertEqual(projection["debt_free_year"], 7)
        self.assertEqual(projection["years"][-1]["remaining_loan_balance"], 0)
        self.assertAlmostEqual(
            projection["years"][0]["cumulative_net_earnings"],
            round(self.offer_a["expected_starting_salary"] - result["offers"]["A"]["monthly_emi"] * 12, 2),
            delta=0.1,
        )

    def test_zero_debt_is_paid_off_before_projection_starts(self):
        self.offer_a.update(annual_scholarships=15000)

        result = compare_offers(self.offer_a, self.offer_a.copy())
        projection = result["offers"]["A"]["post_grad_projection"]

        self.assertEqual(projection["debt_free_year"], 0)
        self.assertTrue(all(year["debt_free"] for year in projection["years"]))

    def test_grace_period_simple_interest_is_added_before_emi(self):
        no_grace = calculate_education_plan(
            annual_tuition=10000,
            annual_living=0,
            annual_family_support=0,
            scholarship_amount=0,
            degree_years=2,
            loan_interest_rate=8.5,
            grace_period_months=0,
        )
        six_month_grace = calculate_education_plan(
            annual_tuition=10000,
            annual_living=0,
            annual_family_support=0,
            scholarship_amount=0,
            degree_years=2,
            loan_interest_rate=8.5,
            grace_period_months=6,
        )

        self.assertEqual(no_grace["loan_principal_at_repayment"], 22550)
        self.assertEqual(six_month_grace["loan_principal_at_repayment"], 23400)
        self.assertGreater(six_month_grace["monthly_emi"], no_grace["monthly_emi"])

    def test_tuition_inflation_changes_yearly_costs_and_funding_gap(self):
        result = calculate_education_plan(
            annual_tuition=10000,
            annual_living=0,
            annual_family_support=0,
            scholarship_amount=0,
            degree_years=2,
            loan_interest_rate=8.5,
            grace_period_months=0,
            annual_tuition_inflation=0.1,
        )

        self.assertEqual(result["net_funding_gap"], 21000)
        self.assertEqual([year["gross_cost"] for year in result["yearly_breakdown"]], [10000, 11000])
        self.assertEqual(result["loan_principal_at_repayment"], 23635)


if __name__ == "__main__":
    unittest.main()
