import json
import unittest
from count import FILENAME, count


class Recount(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(FILENAME.read_text())["rows"]

    def test_recorded_sample(self):
        groups, amounts = count(self.rows)
        self.assertEqual(len(self.rows), 17)
        self.assertEqual(groups, {(True, True): 7, (True, False): 1, (False, False): 9})
        self.assertEqual(sum(amounts.values()), 63500)
        self.assertEqual(amounts[False, False], 51200)

    def test_positive_control(self):
        sample = dict(self.rows[0], escrow_paid=True, is_testnet=False)
        self.assertEqual(count([sample])[0][False, True], 1)

    def test_require_booleans(self):
        for field in ("escrow_paid", "is_testnet"):
            for value in ("false", None, 0, 1):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    count([{**self.rows[0], field: value}])

    def test_reject_wrong_input(self):
        for rows in ([self.rows[0], self.rows[0]], [dict(self.rows[0], status="closed")],
                     [dict(self.rows[0], budget_sats=-1)], [dict(self.rows[0], id="")], {}):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                count(rows)


if __name__ == "__main__":
    unittest.main()
