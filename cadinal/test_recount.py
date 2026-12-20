import json
from pathlib import Path
import unittest

from recount import recount


class TestComparison(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("observations.json").read_text(encoding="utf-8"))

    def test_reading(self):
        self.assertEqual(recount(self.data), {
            "reports": 4, "seconds_between_saves": 773, "balanceCents": 130,
            "Cadin_from_demo": 10, "Cadin_from_non_demo": 3,
            "total_Cadin": 13, "cashRedeemable": False, "received_usd_cents": 0,
        })

    def test_duplicate(self):
        self.data["entries"][1] = self.data["entries"][2]
        with self.assertRaisesRegex(ValueError, "repeated mission"):
            recount(self.data)

    def test_changed_total(self):
        self.data["entries"][1]["amountCadin"] += 1
        with self.assertRaisesRegex(ValueError, "total changed"):
            recount(self.data)

    def test_missing_cash_observation(self):
        del self.data["received_usd_cents"]
        with self.assertRaises(KeyError):
            recount(self.data)

    def test_different_policy(self):
        self.data["after"]["fields"]["cashRedeemable"] = True
        with self.assertRaisesRegex(ValueError, "check the terms"):
            recount(self.data)

    def test_false_as_integer(self):
        self.data["entries"][1]["amountCents"] = True
        with self.assertRaisesRegex(ValueError, "ledger unit"):
            recount(self.data)


if __name__ == "__main__":
    unittest.main()
