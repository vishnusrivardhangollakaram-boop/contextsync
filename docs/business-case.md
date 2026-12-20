# Commercial model and experiment design

[Documentation](README.md) / [Calculation code](../contextsync/economics.py) / [Interactive model](https://contextsync-cricket.streamlit.app/)

## What earns a premium?

A direct sponsor quotes a general cricket ad and an event-specific message separately. A buyer gets evidence of the adjacent revision and active fact at display. The publisher can show its ordinary approved ad when the claim fails. Media.net could retain its contracted share or charge for verified placements if the partner agrees. Price discovery precedes a commercial launch.

The opportunity is **a package of separately approved moments**. A lone century is a useful technical test. It may occur rarely and have very little inventory. Do not guarantee delivery from the maximum number of matches or from total cricket page views.

## Three different questions

| Question | Method | Valid conclusion |
|---|---|---|
| Does the rule prevent the right ads? | Eight intentionally adverse states and two page versions. | Which known conflicts the logic prevents. |
| Can enough ads realistically qualify? | Estimate the share of eligible time, request intensity, page agreement and paid win probability. | Whether to obtain publisher logs and pursue a package. |
| Does it make money? | Randomized pilot against the actual safe production rule. | Net change, uncertainty, buyer value and platform contribution. |

### 1. Offline stress test

The [replay export](../examples/replay.csv) contains 64 decisions, four rules applied to the same 16 synthetic requests. A conflict means the winning claim disagrees with current evidence at decision time. A page-only winner when the heartbeat is stale is counted separately as unverified. A subsequent correction never changes what was known earlier.

| Rule | Century wins | Known conflicts | Unverified wins | Paid | Gross INR |
|---|---:|---:|---:|---:|---:|
| Category | 0 | 0 | 0 | 14 | 1.470 |
| Page tag | 9 | 3 | 2 | 14 | 2.145 |
| Feed only | 6 | 2 | 0 | 14 | 1.920 |
| ContextSync | 4 | 0 | 0 | 14 | 1.770 |

ContextSync gives up ₹0.150 in this replay relative to the feed trigger. Two conflicting wins each lose ₹75 of CPM premium, or ₹0.075 per paid impression. Against broad category targeting, four verified placements add ₹0.300 before costs. Two house messages reflect the injury hold. This is a regression fixture, not a sample of incidence or revenue lift.

### 2. Publisher break-even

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

The high availability case gives +4.95% relative to ₹105. It requires substantial supply. The next question is whether it exists.

### 3. Reachable inventory

Assume a 180-minute live blog with 1,000 requests, a 120-second window per approved event, 80% page agreement conditional on an in-window request and a 75% paid win rate conditional on agreement. For W non-overlapping windows, covered time T = W × 120 seconds. Let B be the ratio of the request rate inside windows to the rate outside them.

```text
In-window share = B × T / (10,800 − T + B × T)
Expected premium wins = 1,000 × in-window share × 0.80 × 0.75
```

At uniform traffic, one qualifying century yields 11.1 in-window requests, 8.9 aligned pages and 6.7 expected paid wins. With the same commercial assumptions it **loses ₹1.80** per 1,000. Five distinct eligible windows yield 33.3 expected wins and **gain ₹0.20**. Four lose ₹0.30. These fractional expectations use unrounded values. The one-window estimate already assumes the milestone actually occurs. Matches with none further dilute returns.

A package adds its own creative, rights and coordination costs. Even ₹0.20 more expense per 1,000 consumes the illustrated gain. Measure the union of qualifying time intervals without double counting. Weight by actual natural requests and actual paid wins. Never increase ad refresh frequency to reach the threshold.

### 4. Other participants

* **Sponsor.** Compare cost per qualified action and cost per verified render against ordinary cricket placements. Track contracted delivery, dispute rate and renewal intent. An agreed qualified action could be a product detail visit with a valid session, measured only with the appropriate permissions.
* **Platform.** Incremental contribution equals retained fees on actual treatment volume minus retained control fees, incremental delivery costs, data licenses, support, credits and amortized integration expense. Do not count the publisher’s whole yield as platform revenue or subtract the same fee twice.
* **Reader.** Monitor verified contradictions, ad complaints and continued reading. A safe claim is still a poor product if it disrupts the editorial experience.

## Experiment protocol

**Hypothesis.** With an agreed premium and sufficient synchronized inventory, verifying each claim raises net publisher revenue per 1,000 eligible opportunities while preserving experience and buyer value.

**Eligibility and control.** Define participating stories, slots, supported templates, commercial approvals and timing before assignment. Keep all triggered opportunities in that cohort, even when the feed is stale, the request times out, an editorial hold occurs or no ad fills. Use the safest current publisher configuration as control. Test deliberately conflicting alternatives offline only.

**Design.** First label boundaries and corrections in historical traces. Then run in shadow mode with no change to billable ads. Investigate disagreements and compare the publisher’s own joint rule. If inventory, rights and price clear the commercial hurdle, enroll a proposed 5% of eligible page loads, split equally between control and treatment within publisher and fixture. Keep a page load in one arm. Partition campaign budgets and pacing so one arm cannot spend the other arm’s allocation. Preserve business-as-usual traffic outside the test.

**Inference.** Use actual paid revenue net of invalidations, credits and incremental costs per 1,000 predeclared opportunities. Estimate the treatment minus control difference as a difference of ratios. Use shadow variance, baseline revenue and commercially meaningful effect to size the test before launch. Plan for 80% power and a two-sided 5% significance level. Account for page and fixture clustering by resampling fixtures and page loads within fixture. Use a fixed horizon across independent matches. A single fixture is descriptive. Report confidence intervals and sample-ratio checks. Do not stop early for a positive interim result.

| Metric | Definition | Decision owner |
|---|---|---|
| Publisher net yield | 1,000 × net publisher receipts / all in-scope opportunities | Product and finance |
| Coverage | Verified wins / all opportunities, plus the separate in-window, agreement and paid-win rates | Ad operations |
| Reader integrity | Independently confirmed known conflicts per 10,000 claim renders, with subsequent corrections tracked separately | Editorial |
| Reader impact | Complaints per 10,000 displays and continued reading after a slot | Publisher research |
| Buyer performance | Qualified actions per 1,000 paid ads, cost per qualified action and budget delivery | Sales and sponsor |
| Service health | Added p95 and p99 latency, missing block references, heartbeat age, suppression delay, paid fill | Serving team |
| Operational cost | Operator minutes per launch, exception review and manual intervention rate | Partner operations |

**Decision.** Halt precise delivery on a severe confirmed contradiction. Hold expansion for added p95 latency above 5 ms or a paid fill decline greater than 0.5 percentage points. These are proposed limits. Agree customer-specific buyer and reader non-inferiority limits before launch. Advance to 25% then 50% only with a positive lower 95% confidence bound for incremental publisher yield, a material gain after integration cost, positive platform contribution, buyer acceptance and intact guardrails. An imprecise positive result warrants more investigation. Negative economics or a cheaper equivalent publisher solution ends the build.
