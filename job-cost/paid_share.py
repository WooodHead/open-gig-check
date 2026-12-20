#!/usr/bin/env python3
"""Offline paid-share satoshi table generator and self-test.

Assumptions: published rate snapshot only, no other fees, and equal-value
whole-bundle prepay where one prepaid balance covers all calls in a group.
All scenarios use estimated costs and hypothetical sales.
"""

import argparse
import csv
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import check

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_CSV_PATH = BASE_DIR / "paid_share.csv"

SCENARIOS: list[tuple[int, int]] = [
    (48, 60),
    (60, 60),
    (30, 60),
]

FIELDNAMES = [
    "paid_jobs",
    "unpaid_jobs",
    "total_jobs",
    "paid_share_pct",
    "model",
    "bundle_sats",
    "one_call_sats",
    "gross_receipts_sats",
    "estimated_usage_sats",
    "gross_minus_usage_sats",
    "min_bundles_needed",
    "upfront_prepay_sats",
    "gross_minus_prepay_sats",
    "remaining_prepay_sats",
]


def format_signed_decimal(value: Decimal) -> str:
    """Format an exact Decimal with an explicit + or - sign when non-zero."""
    text = check.format_decimal(value)
    if value > 0:
        return f"+{text}"
    return text


def min_bundles_for_usage(usage_sats: Decimal, bundle_sats: Decimal) -> int:
    """Return the fewest whole equal-value bundles covering usage_sats."""
    if usage_sats < 0 or bundle_sats <= 0:
        raise ValueError("usage_sats must be >= 0 and bundle_sats must be > 0")
    if usage_sats == 0:
        return 0
    whole, remainder = divmod(usage_sats, bundle_sats)
    return int(whole) + (1 if remainder > 0 else 0)


def compute_group_rows(
    rates: list[dict], paid_jobs: int, total_jobs: int
) -> list[dict]:
    """Compute exact satoshi estimates for one paid/total submission group."""
    if total_jobs <= 0 or paid_jobs < 0 or paid_jobs > total_jobs:
        raise ValueError("Require 0 <= paid_jobs <= total_jobs and total_jobs > 0")

    unpaid_jobs = total_jobs - paid_jobs
    paid_dec = Decimal(paid_jobs)
    total_dec = Decimal(total_jobs)
    paid_share_pct = (paid_dec * Decimal("100")) / total_dec
    gross_receipts_sats = paid_dec * check.GROSS_SATS_PER_JOB

    rows: list[dict] = []
    for base in check.compute_estimates(rates):
        bundle_sats = base["upfront_sats"]
        one_call_sats = base["one_call_sats"]
        estimated_usage_sats = one_call_sats * total_dec
        gross_minus_usage_sats = gross_receipts_sats - estimated_usage_sats
        min_bundles = min_bundles_for_usage(estimated_usage_sats, bundle_sats)
        upfront_prepay_sats = Decimal(min_bundles) * bundle_sats
        gross_minus_prepay_sats = gross_receipts_sats - upfront_prepay_sats
        remaining_prepay_sats = upfront_prepay_sats - estimated_usage_sats

        rows.append(
            {
                "paid_jobs": paid_jobs,
                "unpaid_jobs": unpaid_jobs,
                "total_jobs": total_jobs,
                "paid_share_pct": paid_share_pct,
                "model": base["model"],
                "bundle_sats": bundle_sats,
                "one_call_sats": one_call_sats,
                "gross_receipts_sats": gross_receipts_sats,
                "estimated_usage_sats": estimated_usage_sats,
                "gross_minus_usage_sats": gross_minus_usage_sats,
                "min_bundles_needed": min_bundles,
                "upfront_prepay_sats": upfront_prepay_sats,
                "gross_minus_prepay_sats": gross_minus_prepay_sats,
                "remaining_prepay_sats": remaining_prepay_sats,
            }
        )
    return rows


def compute_all_rows(
    rates: list[dict], scenarios: list[tuple[int, int]] = SCENARIOS
) -> list[dict]:
    """Compute rows for all configured paid-share scenarios in order."""
    all_rows: list[dict] = []
    for paid_jobs, total_jobs in scenarios:
        all_rows.extend(compute_group_rows(rates, paid_jobs, total_jobs))
    return all_rows


def serialize_row(row: dict) -> dict[str, str]:
    """Convert one computed row into CSV strings with explicit diff signs."""
    return {
        "paid_jobs": str(row["paid_jobs"]),
        "unpaid_jobs": str(row["unpaid_jobs"]),
        "total_jobs": str(row["total_jobs"]),
        "paid_share_pct": check.format_decimal(row["paid_share_pct"]),
        "model": row["model"],
        "bundle_sats": check.format_decimal(row["bundle_sats"]),
        "one_call_sats": check.format_decimal(row["one_call_sats"]),
        "gross_receipts_sats": check.format_decimal(row["gross_receipts_sats"]),
        "estimated_usage_sats": check.format_decimal(row["estimated_usage_sats"]),
        "gross_minus_usage_sats": format_signed_decimal(
            row["gross_minus_usage_sats"]
        ),
        "min_bundles_needed": str(row["min_bundles_needed"]),
        "upfront_prepay_sats": check.format_decimal(row["upfront_prepay_sats"]),
        "gross_minus_prepay_sats": format_signed_decimal(
            row["gross_minus_prepay_sats"]
        ),
        "remaining_prepay_sats": check.format_decimal(row["remaining_prepay_sats"]),
    }


def write_paid_share_csv(
    rates_path: Path = check.RATES_PATH,
    output_path: Path = OUTPUT_CSV_PATH,
    scenarios: list[tuple[int, int]] = SCENARIOS,
) -> list[dict]:
    """Generate paid_share.csv from local rates.json."""
    rates = check.load_rates(rates_path)
    rows = compute_all_rows(rates, scenarios)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(serialize_row(row))
    return rows


class PaidShareTests(unittest.TestCase):
    """Verify rejected jobs, bundle crossings, no double-counting, and CSV."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.rates = check.load_rates(check.RATES_PATH)
        cls.rows = compute_all_rows(cls.rates)

    def test_rejected_jobs_still_consume_full_calls(self) -> None:
        by_group = {
            (paid, total): compute_group_rows(self.rates, paid, total)
            for paid, total in SCENARIOS
        }
        for idx in range(len(self.rates)):
            row_80 = by_group[(48, 60)][idx]
            row_100 = by_group[(60, 60)][idx]
            row_50 = by_group[(30, 60)][idx]
            self.assertEqual(
                row_80["estimated_usage_sats"], row_100["estimated_usage_sats"]
            )
            self.assertEqual(
                row_50["estimated_usage_sats"], row_100["estimated_usage_sats"]
            )
            self.assertEqual(
                row_100["gross_receipts_sats"] - row_80["gross_receipts_sats"],
                Decimal("12") * check.GROSS_SATS_PER_JOB,
            )
            self.assertEqual(
                row_100["gross_minus_usage_sats"] - row_50["gross_minus_usage_sats"],
                Decimal("30") * check.GROSS_SATS_PER_JOB,
            )

        zero_paid = compute_group_rows(self.rates, 0, 60)[0]
        self.assertEqual(zero_paid["gross_receipts_sats"], Decimal("0"))
        self.assertEqual(
            zero_paid["gross_minus_usage_sats"], -zero_paid["estimated_usage_sats"]
        )

    def test_crossing_bundle_boundary(self) -> None:
        kimi_k3 = [self.rates[-1]]
        at_86 = compute_group_rows(kimi_k3, 86, 86)[0]
        at_87 = compute_group_rows(kimi_k3, 87, 87)[0]
        self.assertEqual(at_86["min_bundles_needed"], 1)
        self.assertEqual(at_86["upfront_prepay_sats"], Decimal("3000"))
        self.assertEqual(at_86["remaining_prepay_sats"], Decimal("6.297"))
        self.assertEqual(at_87["min_bundles_needed"], 2)
        self.assertEqual(at_87["upfront_prepay_sats"], Decimal("6000"))
        self.assertEqual(at_87["remaining_prepay_sats"], Decimal("2971.4865"))

        exact_fit = [
            {
                "model": "exact-fit-example",
                "input_msat_per_token": Decimal("10"),
                "output_msat_per_token": Decimal("10"),
                "bundle_sats": Decimal("1000"),
            }
        ]
        # One call costs 25 sats. Forty calls use 1,000 sats.
        fit_40 = compute_group_rows(exact_fit, 40, 40)[0]
        fit_41 = compute_group_rows(exact_fit, 40, 41)[0]
        self.assertEqual(fit_40["min_bundles_needed"], 1)
        self.assertEqual(fit_40["remaining_prepay_sats"], Decimal("0"))
        self.assertEqual(fit_41["min_bundles_needed"], 2)
        self.assertEqual(fit_41["remaining_prepay_sats"], Decimal("975"))

    def test_prepay_is_not_double_counted(self) -> None:
        multi_bundle_rows = compute_group_rows([self.rates[-1]], 70, 87)
        for row in self.rows + multi_bundle_rows:
            self.assertEqual(
                row["gross_minus_prepay_sats"] + row["remaining_prepay_sats"],
                row["gross_minus_usage_sats"],
            )
            self.assertEqual(
                row["upfront_prepay_sats"] - row["remaining_prepay_sats"],
                row["estimated_usage_sats"],
            )
            self.assertGreaterEqual(row["remaining_prepay_sats"], Decimal("0"))
            self.assertLess(row["remaining_prepay_sats"], row["bundle_sats"])
            double_counted = (
                row["gross_receipts_sats"]
                - row["upfront_prepay_sats"]
                - row["estimated_usage_sats"]
            )
            self.assertNotEqual(row["gross_minus_prepay_sats"], double_counted)

    def test_csv_matches_recomputation(self) -> None:
        self.assertTrue(OUTPUT_CSV_PATH.exists(), "paid_share.csv must exist")
        with TemporaryDirectory() as tmp:
            recomputed_path = Path(tmp) / "recomputed.csv"
            expected_rows = write_paid_share_csv(check.RATES_PATH, recomputed_path)
            self.assertEqual(
                OUTPUT_CSV_PATH.read_text(encoding="utf-8"),
                recomputed_path.read_text(encoding="utf-8"),
            )

        with OUTPUT_CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(list(reader.fieldnames or []), FIELDNAMES)
            csv_rows = list(reader)

        self.assertEqual(len(csv_rows), len(SCENARIOS) * len(self.rates))
        for expected, actual in zip(expected_rows, csv_rows):
            self.assertEqual(actual, serialize_row(expected))
            for signed_col in ("gross_minus_usage_sats", "gross_minus_prepay_sats"):
                val = Decimal(actual[signed_col])
                if val > 0:
                    self.assertTrue(actual[signed_col].startswith("+"))
                elif val < 0:
                    self.assertTrue(actual[signed_col].startswith("-"))
                else:
                    self.assertEqual(actual[signed_col], "0")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate paid_share.csv or run self-tests."
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run unit tests instead of rewriting paid_share.csv.",
    )
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(PaidShareTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    write_paid_share_csv()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
