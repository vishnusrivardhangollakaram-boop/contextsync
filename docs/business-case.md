# Pilot decision and experiment design

[Overview](README.md) / [General pricing model](../contextsync/pilot.py) / [Live-content extension](live.md)

**Decision today**  
Authorise a shadow test. The example earns a positive net amount and still fails the proposed fill guardrail. Do not expand until a controlled test supports the economics and protects readers and buyers.

## Define the unit before measuring

The primary outcome is incremental net publisher revenue per 1,000 eligible ad opportunities. Assign the opportunity before the contextual rule runs. Count every request in scope, including holds, failed lookups, timeouts and no-fills. A second check or a safe retry does not generate another opportunity.

**Net yield** = 1,000 × (actual publisher receipts after credits − incremental publisher costs) ÷ in-scope opportunities. Calculate the treatment and control ratios separately, then subtract. Use realised receipts, not submitted bids. The simulator treats a winning equal-priority CPM as net price. Existing production pricing remains authoritative.

## Worked example

The illustrative control fills 1,000 requests at ₹90 CPM. In treatment, U impressions earn a different rate R, L become unfilled and the remaining 1,000 − U − L retain ₹90. Added costs are C per 1,000 opportunities. None of these values is an observed market rate.

```text
Change in INR per 1,000 = U × (R − 90) / 1,000 − L × 90 / 1,000 − C
```

At R = ₹140, U = 80, L = 15 and C = ₹2, higher prices add ₹4.00. Lost fill costs ₹1.35. After the extra ₹2, net yield moves from ₹90.00 to ₹90.65. It takes 68 higher-price wins to exceed the control at that fill loss. At 67 the change is exactly zero.

| Lost fills / 1,000 | Incremental yield at 80 wins | Fill loss | Decision under the proposed limits |
|---:|---:|---:|---|
| 5 | +₹1.55 | 0.5 pp | Eligible for further testing, subject to all other gates |
| 15 | +₹0.65 | 1.5 pp | Hold. Positive yield masks excess fill loss. |
| 25 | −₹0.25 | 2.5 pp | Hold. Both checks fail. |

This is sensitivity analysis. A single forecast does not establish demand. Use the publisher’s true control yield, eligible traffic, price distribution, displaced bids, contract costs and fill rate before setting terms. Do not infer annual revenue from the illustration. The [live study](live.md) has its own inventory, bids and control. Its results must never be combined with these figures.

## Who benefits and who bears cost?

| Participant | Value to verify | Measurement |
|---|---|---|
| Publisher | More realised value without excessive unsold inventory | Net yield, paid fill and credits by section |
| Advertiser | More suitable placements at an acceptable price | Qualified actions per 1,000 renders, cost per qualified action, dispute rate and renewal intent |
| Reader | Fewer irrelevant or inappropriate messages | Blind relevance labels, complaints per 10,000 rendered ads, continued reading after the slot |
| Platform | Reuse and retained revenue exceed incremental costs | Change in retained fees less incremental delivery, licensing, integration, support and credits |
| Ad operations | Less setup and investigation work | Median minutes per accepted setup and dispute, errors per campaign, operator overrides |

Define a qualified action with the buyer before testing, for example an approved product detail visit. Only measure actions under the appropriate permissions. Do not equate publisher revenue with platform revenue or double count a platform fee already deducted from publisher receipts.

## Evidence ladder

**1. Offline study.** Sample supported and unsupported publisher sections, ordinary and sensitive topics, mixed signals, corrections and stale labels. Two reviewers independently label topic, commercial suitability and action. Adjudicate disagreement. Keep all revisions of a story together and hold out publishers, languages and future dates. Compare the local production policy, text-only rules and combined policy on identical inputs.

Report precision (correct targeted decisions / all targeted decisions), recall (correct targeted decisions / in-scope labelled examples), abstention rate and incorrect exclusions. Also report the share of eligible losing bids, separating price losses from policy blocks. Include a confusion table and inspect failures by category. The [18-title exercise](evidence.md) demonstrates the method only. It cannot set deployment thresholds.

**2. Shadow traffic.** Run decisions beside current delivery without changing billable ads. Replay actual traffic at peak and twice peak. Estimate baseline variance, exposure, commercial effect size, setup effort and incremental latency. Record missing-revision and hold rates. Stop if a cheaper local rule performs just as well or rights and permissions are unavailable.

**3. Randomised exposure.** Start with one slot on mobile reviews and travel guides. Define eligible pages, slot formats and approval paths before assignment. Enrol a proposed 5% of eligible page loads, split equally by arm within publisher, section and device. Keep a page load in one arm. Control uses the safest existing publisher rule. Treatment adds the context filter and final check. Preserve creative, floor, budget and deal terms. Partition pacing and spend to prevent one arm consuming the other arm’s allocation.

**4. Inference.** Prespecify a minimum commercially worthwhile gain, test horizon and stop rules before exposure. Use pilot variance to size for 80% power at two-sided 5% significance. Estimate the difference of ratios by resampling stories and page loads within stories. Check sample ratios, exposure completeness and concentration in a few articles. Cover a full business cycle and the planned sample. Avoid early stops on positive interim results. For a live extension, use match-level clusters spanning independent matches.

## Release and stop rules

| Signal | Proposed decision | Owner |
|---|---|---|
| Severe confirmed suitability breach, commercial render on hold or duplicate charge | Immediately disable affected targeting, verify suppression and reconcile delivery | Serving on-call and editorial |
| Added p95 latency exceeds 5 ms or paid fill falls by more than 0.5 percentage points | Freeze expansion and diagnose cache, timeout and exclusions | Serving and yield teams |
| Reader impact or buyer performance outside pre-agreed tolerance | Pause the affected segment. Investigate complaints and buyer economics before resuming. | Publisher research and sales |
| Positive net yield estimate with wide uncertainty | Do not expand. Review power and costs at the planned decision point. | Experiment owner |
| Positive lower 95% bound, commercially meaningful gain, better audited relevance, positive platform contribution and intact safeguards | Expand to 25%, then 50%, repeating the same checks | Product, finance and publisher |

These are proposed decision rules. The partner must agree latency, reader and buyer thresholds before any commercial exposure. If safe broad demand is unavailable, leave the slot empty or use an allowed house message. Preserve the existing publisher hold even during rollback.
