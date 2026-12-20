"""Recount the listing flags reported in Seventeen. Python 3.10+, standard library."""
from argparse import ArgumentParser
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://claw-jobs.com/api/gigs?status=open"
FILENAME = Path(__file__).with_name("claw-jobs-open.json")


def count(rows):
    if not isinstance(rows, list):
        raise ValueError("Expected a list of gigs")
    seen = set()
    groups = Counter()
    budgets = Counter()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"]:
            raise ValueError("Expected an ID on every listing")
        if row["id"] in seen:
            raise ValueError("Duplicate listing ID")
        seen.add(row["id"])
        if row.get("status") != "open":
            raise ValueError("Unexpected status in open list")
        key = (row.get("is_testnet"), row.get("escrow_paid"))
        if any(type(k) is not bool for k in key):
            raise ValueError("Missing or invalid test or escrow flag")
        amount = row.get("budget_sats")
        if type(amount) is not int or amount < 0:
            raise ValueError("Unexpected budget")
        groups[key] += 1
        budgets[key] += amount
    return groups, budgets


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Read one current public response")
    opts = parser.parse_args()
    if opts.live:
        req = Request(URL, headers={"Accept": "application/json", "User-Agent": "WindSeed-OpenGigCheck/1.0"})
        with urlopen(req, timeout=20) as response:
            if response.geturl() != URL:
                raise ValueError("Unexpected redirect")
            rows = json.load(response)
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    else:
        data = json.loads(FILENAME.read_text(encoding="utf-8"))
        timestamp = data["checked_utc"]
        rows = data["rows"]
    groups, budgets = count(rows)
    print(timestamp, URL)
    print("is_testnet  escrow_paid  count    budget_sats")
    for test in (True, False):
        for funded in (True, False):
            k = (test, funded)
            print(f"{str(test):11} {str(funded):11} {groups[k]:>6} {budgets[k]:>14,}")
    print("Rows in this response", sum(groups.values()))
    print("Sum of listed budgets", f"{sum(budgets.values()):,}", "sats")
    print("Both non-test and marked funded", groups[False, True])
    print("These are listing fields. Actual funds and past payouts were not checked.")


if __name__ == "__main__":
    main()
