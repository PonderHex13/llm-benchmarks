import unittest
from app import calc
from tests.test_app import Lists


class Fees(unittest.TestCase):
    def test_position_includes_fees(self):
        pos = calc.position([{"quantity": 1, "price": 100, "fee": 2}, {"quantity": 3, "price": 200, "fee": 2}])
        self.assertEqual((pos["spent"], pos["average"]), (704, 176))

    def test_gain_counts_fees(self):
        pos = calc.position([{"quantity": 1, "price": 100, "fee": 2}, {"quantity": 3, "price": 200, "fee": 2}])
        self.assertEqual(calc.value_position(pos, 200)["gain"], 96)

    def test_no_fee_unchanged(self):
        pos = calc.position([{"quantity": 2, "price": 50, "fee": 0}])
        self.assertEqual(pos["average"], 50)


class PortfolioPage(Lists):
    def test_page_average_with_fee(self):
        data = {"cg_id": "bitcoin", "day": "2025-06-01", "quantity": "2", "price": "50", "fee": "1"}
        self.client.post("/purchases", data=data)
        self.assertIn("50.50", self.client.get("/portfolio").text)
