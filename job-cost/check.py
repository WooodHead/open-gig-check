#!/usr/bin/env python3
"""Offline cost estimate generator and self-test from local rates.json."""

import csv
from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

BASE_DIR = Path(__file__).resolve().parent
RATES_PATH = BASE_DIR / "rates.json"
OUTPUT_CSV_PATH = BASE_DIR / "estimate.csv"

INPUT_TOKENS = Decimal("2000")
OUTPUT_TOKENS = Decimal("500")
MSATS_PER_SAT = Decimal("1000")
HUNDRED_CALLS = Decimal("100")
GROSS_SATS_PER_JOB = Decimal("21")

FIELDNAMES = [
    "model",
    "upfront_sats",
    "one_call_sats",
    "one_hundred_calls_sats",
    "calls_in_bundle_budget",
    "jobs_to_equal_bundle_price_at_21_sats",
]


def format_decimal(value: Decimal) -> str:
    """Format an exact Decimal value without scientific notation or extra zeros."""
    normalized = value.normalize()
    if normalized == 0:
        return "0"
    return format(normalized, "f")


def load_rates(path: Path = RATES_PATH) -> list[dict]:
    """Load local rate snapshot preserving exact Decimal precision and order."""
    raw_text = path.read_text(encoding="utf-8")
    return json.loads(raw_text, parse_float=Decimal, parse_int=Decimal)


def compute_estimates(rates: list[dict]) -> list[dict]:
    """Compute illustrative satoshi estimates without intermediate rounding."""
    rows: list[dict] = []
    for entry in rates:
        upfront_sats = Decimal(entry["bundle_sats"])
        input_rate = Decimal(entry["input_msat_per_token"])
        output_rate = Decimal(entry["output_msat_per_token"])

        one_call_msat = INPUT_TOKENS * input_rate + OUTPUT_TOKENS * output_rate
        one_call_sats = one_call_msat / MSATS_PER_SAT
        one_hundred_calls_sats = one_call_sats * HUNDRED_CALLS

        calls_in_bundle_budget, _ = divmod(upfront_sats, one_call_sats)
        whole_jobs, remainder = divmod(upfront_sats, GROSS_SATS_PER_JOB)
        gross_jobs = whole_jobs + (Decimal("1") if remainder > 0 else Decimal("0"))

        rows.append(
            {
                "model": entry["model"],
                "upfront_sats": upfront_sats,
                "one_call_sats": one_call_sats,
                "one_hundred_calls_sats": one_hundred_calls_sats,
                "calls_in_bundle_budget": int(calls_in_bundle_budget),
                "jobs_to_equal_bundle_price_at_21_sats": int(gross_jobs),
            }
        )
    return rows


def write_estimate_csv(
    rates_path: Path = RATES_PATH, output_path: Path = OUTPUT_CSV_PATH
) -> list[dict]:
    """Generate estimate.csv from rates.json in original row order."""
    rates = load_rates(rates_path)
    rows = compute_estimates(rates)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "model": row["model"],
                    "upfront_sats": format_decimal(row["upfront_sats"]),
                    "one_call_sats": format_decimal(row["one_call_sats"]),
                    "one_hundred_calls_sats": format_decimal(
                        row["one_hundred_calls_sats"]
                    ),
                    "calls_in_bundle_budget": str(row["calls_in_bundle_budget"]),
                    "jobs_to_equal_bundle_price_at_21_sats": str(
                        row["jobs_to_equal_bundle_price_at_21_sats"]
                    ),
                }
            )
    return rows


class EstimateCheckTests(unittest.TestCase):
    """Check the CSV and the assumptions behind the example."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_rates = load_rates(RATES_PATH)
        with TemporaryDirectory() as tmp:
            test_path = Path(tmp) / "example.csv"
            cls.computed_rows = write_estimate_csv(RATES_PATH, test_path)
            with test_path.open("r", encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                cls.csv_fieldnames = list(reader.fieldnames or [])
                cls.csv_rows = list(reader)

    def test_csv_headers_and_original_order(self) -> None:
        self.assertEqual(
            (self.csv_fieldnames, [row["model"] for row in self.csv_rows]),
            (FIELDNAMES, [entry["model"] for entry in self.raw_rates]),
        )

    def test_first_and_last_model_exact_decimal_values(self) -> None:
        expected_endpoints = [
            {
                "model": "deepseek-ai/DeepSeek-V4-Flash-0731",
                "upfront_sats": "1000",
                "one_call_sats": "1.0075",
                "one_hundred_calls_sats": "100.75",
                "calls_in_bundle_budget": "992",
                "jobs_to_equal_bundle_price_at_21_sats": "48",
            },
            {
                "model": "moonshotai/Kimi-K3",
                "upfront_sats": "3000",
                "one_call_sats": "34.8105",
                "one_hundred_calls_sats": "3481.05",
                "calls_in_bundle_budget": "86",
                "jobs_to_equal_bundle_price_at_21_sats": "143",
            },
        ]
        self.assertEqual([self.csv_rows[0], self.csv_rows[-1]], expected_endpoints)

    def test_floor_calls_and_ceiling_gross_jobs(self) -> None:
        bounds_ok = all(
            Decimal(row["calls_in_bundle_budget"]) * row["one_call_sats"]
            <= row["upfront_sats"]
            < (Decimal(row["calls_in_bundle_budget"]) + Decimal("1"))
            * row["one_call_sats"]
            and (Decimal(row["jobs_to_equal_bundle_price_at_21_sats"]) - Decimal("1"))
            * GROSS_SATS_PER_JOB
            < row["upfront_sats"]
            <= Decimal(row["jobs_to_equal_bundle_price_at_21_sats"]) * GROSS_SATS_PER_JOB
            for row in self.computed_rows
        )
        self.assertTrue(bounds_ok)

    def test_one_and_one_hundred_calls(self) -> None:
        for item, row in zip(self.raw_rates, self.csv_rows):
            expected = item["input_msat_per_token"] * 2 + item["output_msat_per_token"] / 2
            self.assertEqual(Decimal(row["one_call_sats"]), expected)
            self.assertEqual(Decimal(row["one_hundred_calls_sats"]), expected * 100)

    def test_when_the_gross_fee_cannot_cover_one_call(self) -> None:
        costly = [r for r in self.computed_rows if r["one_call_sats"] >= GROSS_SATS_PER_JOB]
        self.assertEqual([r["model"] for r in costly],
                         ["moonshotai/Kimi-K3.1-Pro", "moonshotai/Kimi-K3"])
        for row in costly:
            self.assertLess(row["calls_in_bundle_budget"], row["jobs_to_equal_bundle_price_at_21_sats"])

    def test_changing_the_upfront_price_does_not_change_the_unit_rate(self) -> None:
        changed = dict(self.raw_rates[0], bundle_sats=5000)
        row = compute_estimates([changed])[0]
        self.assertEqual(row["one_call_sats"], Decimal("1.0075"))
        self.assertEqual(row["jobs_to_equal_bundle_price_at_21_sats"], 239)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(EstimateCheckTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    write_estimate_csv()
