# Optional extension • Live-content verification

[Documentation](README.md) / [Calculation code](../contextsync/economics.py) / [Interactive model](https://contextsync.streamlit.app/)

![Two versions of a live page both show 100. Only the page with current event E57 receives the claim.](images/events.jpg)

## What earns a premium?

A direct sponsor quotes a general cricket ad and an event-specific message separately. A buyer gets evidence of the adjacent revision and active fact at display. The publisher can show its ordinary approved ad when the claim fails. Media.net could retain its contracted share or charge for verified placements if the partner agrees. Price discovery precedes a commercial launch.

For this extension, consider **a package of separately approved moments**. A lone century is a useful technical test. It may occur rarely and have very little inventory. Do not guarantee delivery from the maximum number of matches or from total cricket page views.

## Three different questions

| Question | Method | Valid conclusion |
|---|---|---|
| Does the rule prevent the right ads? | Eight intentionally adverse states and two page versions. | Which known conflicts the logic prevents. |
| Can enough ads realistically qualify? | Estimate the share of eligible time, request intensity, page agreement and paid win probability. | Whether to obtain publisher logs and pursue a package. |
| Does it make money? | Randomized pilot against the actual safe production rule. | Net change, uncertainty, buyer value and platform contribution. |

## 1. Offline stress test

The [replay export](../examples/replay.csv) contains 64 decisions, four rules applied to the same 16 synthetic requests. A conflict means the winning claim disagrees with current evidence at decision time. A page-only winner when the heartbeat is stale is counted separately as unverified. A subsequent correction never changes what was known earlier.

| Rule | Century wins | Known conflicts | Unverified wins | Paid | Gross INR |
|---|---:|---:|---:|---:|---:|
| Category | 0 | 0 | 0 | 14 | 1.470 |
| Page tag | 9 | 3 | 2 | 14 | 2.145 |
| Feed only | 6 | 2 | 0 | 14 | 1.920 |
| ContextSync | 4 | 0 | 0 | 14 | 1.770 |

ContextSync gives up ₹0.150 in this replay relative to the feed trigger. Two conflicting wins each lose ₹75 of CPM premium, or ₹0.075 per paid impression. Against broad category targeting, four verified placements add ₹0.300 before costs. Two house messages reflect the injury hold. This is a regression fixture, not a sample of incidence or revenue lift.

## 2. Publisher break-even

For illustration, the control fills all 1,000 opportunities at ₹105 per thousand impressions. The treatment earns ₹180 on each thousand premium ads, ₹105 for general ads and ₹90 for independent stationery ads. CPM values are net to the publisher before the extra ₹2 cost per 1,000 opportunities. The 20 stationery impressions represent a deliberately assumed opportunity cost. They are independent of the replay.

Let P be paid premium wins, S be stationery wins, U be unfilled opportunities, R be premium CPM and C be added publisher cost per 1,000 opportunities.

```text
General wins = 1,000 − P − S − U
Net change in INR per 1,000 = [P × (R − 105) − 15S − 105U] / 1,000 − C
```

With S = 20, U = 0, R = 180 and C = 2, a gain requires more than 2,300 / 75 = 30.667 wins. **31** is the first whole count above zero. At exactly 31, the incremental gain is only ₹0.025. This is an arithmetic threshold, not an investment hurdle.

| Scenario | Premium | General | Stationery | Unfilled | Net INR | Change |
|---|---:|---:|---:|---:|---:|---:|
| Weak demand | 20 | 960 | 20 | 0 | 104.20 | −0.80 |
| First positive count | 31 | 949 | 20 | 0 | 105.025 | +0.025 |
| High availability | 100 | 880 | 20 | 0 | 110.20 | +5.20 |
| High availability with fill loss | 100 | 830 | 20 | 50 | 104.95 | −0.05 |

The hypothetical 100-win mix gives +4.95% relative to ₹105. It requires substantial supply. The next question is whether it exists.

## 3. Reachable inventory

Assume a 180-minute live blog with 1,000 requests, a 120-second window per approved event, 80% page agreement conditional on an in-window request and a 75% paid win rate conditional on agreement. For W non-overlapping windows, covered time T = W × 120 seconds. Let B be the ratio of the request rate inside windows to the rate outside them.

```text
In-window share = B × T / (10,800 − T + B × T)
Expected premium wins = 1,000 × in-window share × 0.80 × 0.75
```

At uniform traffic, one qualifying century yields 11.1 in-window requests, 8.9 aligned pages and 6.7 expected paid wins. With the same commercial assumptions it **loses ₹1.80** per 1,000. Five distinct eligible windows yield 33.3 expected wins and **gain ₹0.20**. Four lose ₹0.30. These fractional expectations use unrounded values. The one-window estimate already assumes the milestone actually occurs. Matches with none further dilute returns.

A package adds its own creative, rights and coordination costs. Even ₹0.20 more expense per 1,000 consumes the illustrated gain. Measure the union of qualifying time intervals without double counting. Weight by actual natural requests and actual paid wins. Never increase ad refresh frequency to reach the threshold.


## 4. Compare a credible alternative

Give the publisher the same prepared page, ordered scorer evidence, standard approval and default prices. A rule that checks whether both sources report a century still makes one error when two different events show the same score. Adding the exact event ID removes it on these inputs.

| Method | Conflicts | Same price as ContextSync | Gross |
|---|---:|---:|---:|
| Local milestone flag | 1 | 15 / 16 | ₹1.845 |
| Local exact event | 0 | 16 / 16 | ₹1.770 |
| ContextSync | 0 | 16 / 16 | ₹1.770 |

The [comparison](../evaluation/report.py) is deliberately limited to one match, player and milestone. Its input ledger has already resolved ordering and withdrawals. This tie establishes no product moat or superiority. Measure engineering hours, setup time, exception handling and how often reusable evidence resolves a real dispute. Prefer the local implementation if it is safe and cheaper.

## 5. Reproduce the example

In **Ad preview**, choose Live score and then Scorer withdraws. Under **Live updates**, try Split view, Correction and New century. The controls change the sponsorship bid, freshness limit, approval window and fallback. The live subsection of **Pilot economics** uses the same bid and duration. It asks for page alignment and paid-win rates separately because the equal-weight replay cannot estimate traffic incidence. The phase-one general pilot has a separate control and denominator.

A production agreement needs rights-cleared match data, creative approvals, a definition of which corrections trigger credits and a policy for embargoed or sensitive events. Avoid guaranteeing a number of premium impressions until measured supply supports it. Cap the pilot and apply the [general safeguards](business-case.md).
