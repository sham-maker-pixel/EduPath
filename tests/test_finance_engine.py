import unittest

from finance_engine import compare_offers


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
        self.assertEqual(result["offers"]["A"]["debt_to_income_ratio"], 19.0)
        self.assertEqual(result["offers"]["B"]["net_funding_gap"], 80000)
        self.assertEqual(result["comparison"]["winner"], "A")
        self.assertEqual(result["comparison"]["net_4_year_savings_a_vs_b"], 30000)
        self.assertEqual(result["comparison"]["monthly_emi_savings_a_vs_b"], 475.09)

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


if __name__ == "__main__":
    unittest.main()
