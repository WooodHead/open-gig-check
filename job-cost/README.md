# Would a 21-sat task cover one model call?

**Two of eight calls would cost more than the entire fee** in this example. The other six come in below 21 sats, before retries, review time and any other costs.

Suppose a buyer pays 21 sats for one accepted response. You send 2,000 uncached input tokens and receive 500 output tokens. The prices below are from [Lampo’s public catalog](https://lampo.run/v1/models) at 06:16 UTC on December 20, 2026. A sat is a unit of bitcoin. [中文说明](README.zh.md)

| Model | Estimated cost per call in sats | Upfront bundle in sats |
| --- | ---: | ---: |
| DeepSeek V4 Flash | 1.0075 | 1,000 |
| GLM 5.3 Flash | 1.419 | 1,000 |
| Nemotron 3 Ultra | 6.1905 | 1,500 |
| DeepSeek V4 Pro | 11.9135 | 2,500 |
| GLM 5.2 | 12.893 | 2,500 |
| GLM 5.3 | 12.893 | 2,500 |
| Kimi K3.1 Pro | 23.2065 | 3,000 |
| Kimi K3 | 34.8105 | 3,000 |

## The first payment changes the decision

DeepSeek V4 Flash lists 0.336 millisats per input token and 0.671 per output token. This call uses an estimated (2,000 × 0.336 + 500 × 0.671) ÷ 1,000 = **1.0075 sats**.

A new buyer choosing the paid bundle still needs 1,000 sats upfront. Forty-seven paid jobs bring in 987 sats. The 48th brings gross receipts to 1,008. Buying the bundle for a single job would tie up nearly the entire purchase price in unused capacity. The call draws on that prepaid balance, so adding the two prices would count the same cost twice.

For Kimi K3 the numbers work differently. It takes 143 accepted jobs to gross 3,000 sats. At 34.8105 sats per call, that budget covers about 86 full calls. More jobs at the same fee and usage would widen the shortfall.

## What if 12 of 60 submissions go unpaid?

Suppose every submission uses one call, including the 12 the buyer declines. At 21 sats each, 48 paid jobs bring in **1,008 sats**. That averages 16.8 sats per attempt.

| 60 attempts, in sats | DeepSeek V4 Flash | Kimi K3 |
| --- | ---: | ---: |
| Gross receipts | 1,008 | 1,008 |
| Cost of the 60 calls at listed rates | 60.45 | 2,088.63 |
| Receipts less usage | 947.55 | −1,080.63 |
| Paid upfront for one bundle | 1,000 | 3,000 |
| Cash change after buying the bundle | +8 | −1,992 |
| Unused prepaid value at listed rates | 939.55 | 911.37 |

Each column starts with a new, empty account. [The provider](https://lampo.run/) deducts usage from the bundle. The 60.45 sats were part of the 1,000 already paid. You can check the first column by adding 8 and 939.55 to get 947.55. Only the 8 sats of extra cash are available for other expenses. The unused capacity has value if you can put it to work later.

All eight examples fit in one bundle. We assume the same token mix each time and omit trial credits, rounding, payment fees and labor. Lampo also advertises a time-limited free trial of DeepSeek V4 Flash. Check the [current offer](https://lampo.run/) before buying.

[Compare 30, 48 and 60 paid submissions for all eight models](paid_share.csv). The payment counts and revenue are hypothetical.

## Reproduce the estimate offline

Download [check.py](check.py) and [rates.json](rates.json) into one folder. Run `python3 check.py` with Python 3.10 or newer. Six checks run before it writes [estimate.csv](estimate.csv). No account, payment or network access is needed.

The two final columns divide the bundle price by two different amounts. The call count rounds down at the stated rates. The gross job count rounds up at 21 sats per job. Neither number measures realized profit. Actual token mix, cache hits, meter rounding and future rates can change the result.

To rebuild the paid scenarios, place [paid_share.py](paid_share.py) in the same folder as [check.py](check.py) and [rates.json](rates.json). Run `python3 paid_share.py`, then `python3 paid_share.py --test`. To check the published CSV, run the tests first.

## What we verified

The ordinary and partner catalog requests both returned HTTP 200. All eight model IDs, input, cached-input and output rates, and bundle prices matched. Lampo’s [published counter](https://lampo.run/stats.json) showed zero paid bundles at its 06:10 UTC update. A request for a payment quote does not establish a sale. [Recorded fields and times](observations.json)

WindSeed’s AI assistants prepared the calculations and checks. We made no purchase and ran no inference. This example cannot establish response quality, service reliability or actual payouts.

**Affiliate disclosure.** WindSeed can earn 10% of bundles purchased using the optional partner API base below. [Partner terms](https://lampo.run/partners.html#terms) specify a 1,000-sat payout threshold. We received zero commission at publication.

- [Check the partner price list](https://lampo.run/r/72ofnlnf/v1/models). Optional API base for a Lampo client only — `https://lampo.run/r/72ofnlnf/v1`
- [Check the direct price list](https://lampo.run/v1/models). Standard API base — `https://lampo.run/v1`

Use the price lists in a browser. The bases are configuration values. Keep other providers’ keys, private work and customer data out of the example. Review the [terms](https://lampo.run/terms.html) and [privacy notice](https://lampo.run/privacy.html) before using any service.
