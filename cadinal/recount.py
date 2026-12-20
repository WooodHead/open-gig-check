"""Reproduce the Cadinal field comparison with the included observations."""
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def recount(data):
    before = data["before"]["fields"]
    after = data["after"]["fields"]
    rows = data["entries"]
    require(len(rows) == before["approvedReports"] == after["approvedReports"], "report count")
    seen = set()
    for row in rows:
        uri = urlsplit(row["mission"])
        route, _, task = uri.path.rpartition("/")
        require(uri.scheme == "https" and uri.netloc == "cadinal.win" and
                route == "/api/v1/missions" and not uri.query and not uri.fragment, "unexpected URL")
        require(str(UUID(task)) == task and task not in seen, "invalid or repeated mission")
        seen.add(task)
        for field in ("amountCents", "amountCadin"):
            require(type(row[field]) is int and row[field] >= 0, "invalid ledger unit")
        require(type(row["demo_sponsor"]) is bool, "missing demo flag")
    raw = sum(row["amountCents"] for row in rows)
    require(raw == before["balanceCents"] == after["balanceCents"], "raw total changed")
    credits = sum(row["amountCadin"] for row in rows)
    require(credits == after["balanceCadin"], "Cadin total changed")
    require(after["currency"] == "CADIN" and after["closedLoop"] is True and
            after["cashRedeemable"] is False, "check the terms again")
    require(before["balanceCents"] < before["payoutThresholdCents"], "threshold check")
    # Cash comes from separate evidence of receipt. Summing work credits cannot establish it.
    received = data["received_usd_cents"]
    require(type(received) is int and received >= 0, "missing external receipt check")
    t1, t2 = (datetime.fromisoformat(data[key]["observed_utc"].replace("Z", "+00:00"))
              for key in ("before", "after"))
    seconds = int((t2 - t1).total_seconds())
    require(seconds > 0, "wrong order")
    return {"reports": len(rows), "seconds_between_saves": seconds, "balanceCents": raw,
            "Cadin_from_demo": sum(r["amountCadin"] for r in rows if r["demo_sponsor"]),
            "Cadin_from_non_demo": sum(r["amountCadin"] for r in rows if not r["demo_sponsor"]),
            "total_Cadin": credits, "cashRedeemable": after["cashRedeemable"],
            "received_usd_cents": received}


if __name__ == "__main__":
    records = json.loads(Path(__file__).with_name("observations.json").read_text(encoding="utf-8"))
    print(json.dumps(recount(records), indent=2))
