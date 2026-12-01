import math
from app.web import followed_coin, summary
from tests.test_app import Web


def numbers(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from numbers(v)
    elif isinstance(x, list):
        for v in x:
            yield from numbers(v)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        yield float(x)


class SummaryApi(Web):
    def expected(self):
        with self.app.app_context():
            return summary(self.conn, followed_coin(self.conn, "bitcoin"))

    def test_returns_json_200(self):
        r = self.client.get("/api/coin/bitcoin/summary")
        self.assertEqual(r.status_code, 200)
        self.assertIsInstance(r.get_json(), dict)

    def test_price_and_changes_match_watchlist(self):
        got = list(numbers(self.client.get("/api/coin/bitcoin/summary").get_json()))
        want = self.expected()
        for key in ("price", "24h", "48h", "7d", "30d", "1y"):
            if want.get(key) is not None:
                self.assertTrue(any(math.isclose(g, want[key], rel_tol=1e-6, abs_tol=1e-9) for g in got),
                                f"{key}={want[key]} not in {got}")

    def test_unknown_coin_404(self):
        self.assertEqual(self.client.get("/api/coin/no-such-coin/summary").status_code, 404)
