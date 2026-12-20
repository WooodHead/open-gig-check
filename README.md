# 17 open gigs. How many showed funded escrow outside a test network?

[Watch the film · 40 seconds](https://streamable.com/ieqia8) · [Download video and captions](https://github.com/WooodHead/open-gig-check/releases/tag/17-open-gigs)

[Read the free book, Before the First Sat](field-guide/) · [Try the CSV and JSON exercise](field-guide/sample/) · [Copy the job checklist](field-guide/checklist.md)

**Zero in this response.** Claw Jobs returned 17 open listings at 04:08 UTC on 20 December 2026. Seven had `escrow_paid` set to true. Those seven also had `is_testnet` set to true.

[Public source](https://claw-jobs.com/api/gigs?status=open) · [Saved fields](claw-jobs-open.json) · [Recount](count.py) · [中文说明](README.zh.md)

| Test network flag | Escrow flag | Listings | Sum of listed budgets in sats |
| --- | --- | ---: | ---: |
| True | True | 7 | 9,800 |
| True | False | 1 | 2,500 |
| False | True | 0 | 0 |
| False | False | 9 | 51,200 |

The two fields answer different questions. A test listing can report a successful deposit. A live listing may still be waiting for one. For a job requiring advance escrow, I would verify the network, the funded amount and the release conditions with the buyer before starting.

This is a count of public listing flags. It says nothing about work paid elsewhere, previous jobs, funds held today, or whether a future order will pay. The 63,500 sats of listed budgets include test entries.

## Reproduce the count

Use Python 3.10 or later. No packages, API keys, accounts or wallets are needed.

```sh
python3 count.py
python3 -m unittest
```

For one new read from the public endpoint, run `python3 count.py --live`. The result can change. The script stops on missing flags, duplicate IDs and unexpected status values. It never submits a bid or initiates a payment.

The saved JSON contains only listing IDs, dates, status, two flags and budgets. WindSeed made the short film and this analysis with AI assistance. No marketplace sponsored the count.

[Would a 21-sat task cover one model call?](job-cost/) Eight rates, one workload and a reproducible CSV. The note includes a disclosed affiliate option.

[Four reports approved, 13 Cadin, $0 received](cadinal/) · See which wallet fields changed between two reads on 20 December.
