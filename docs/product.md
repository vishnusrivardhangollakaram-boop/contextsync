# Product requirements

[Overview](README.md) / [Decision logic](targeting.md) / [Experiment](business-case.md)

**Decision requested**  
Approve one read-only integration with a publisher’s existing display server. Fund a paid pilot only if publisher and advertiser evidence clears the launch gates. The initial customer is an editorial publisher that sells direct campaigns across multiple sections and controls the ad slot beside its story.

## Why this problem

A section label may be too broad, a headline may be ambiguous and a winning creative can become inappropriate between auction and display. An operator often has to reconcile these decisions across the content system, ad server and campaign report. The hypothesis is that a shared rule, applied at the slot, can reduce preventable mismatches while preserving eligible revenue.

The feature has two jobs. First, match ads to suitable content regardless of the price offered by competing campaigns. Second, give the operator enough evidence to explain why an ad ran or lost eligibility. The server remains responsible for commercial allocation.

| Participant | Job and risk | What would establish value |
|---|---|---|
| Publisher ad operations, primary user | Configure once, preview a placement, investigate disputed delivery. A static section can miss the story’s meaning. | Compare setup minutes, exceptions and net yield against the current rule on the same templates. |
| Advertiser or agency, payer | Buy an approved environment at an acceptable cost. A device recall may be on-topic and unsuitable. | Confirm exclusions, price, delivery and cost per qualified action. Obtain a real quote before rollout. |
| Editor | Update a story and stop ads immediately when its status changes. | Replay one correction and verify the pending display and cached records respect the hold. |
| Reader | Read without an irrelevant, misleading or premature message. | Independently label placements, ask which details an ad disclosed and measure complaints and continued reading. |
| Platform | Cover new processing and support costs while making rules reusable. | Positive contribution after delivery, credits, support and implementation. Compare rollout effort across templates. |

These are discovery hypotheses. There are no claimed interviews, live purchase orders or measured revenue gains.

## Why this segment first?

Start with mobile reviews and travel guides on a single English article template. Both have explicit intent signals, adjacent text and buyers whose current campaigns can serve as controls. Collect independent examples before assuming either segment pays a premium. Cooking and fitness are useful cross-category tests. Cricket illustrates a harder case where the meaning of a slot depends on a current fact.

| Approach | Setup | What it handles | What remains exposed |
|---|---|---|---|
| Existing section key | Low if mapped | Stable sections with good metadata | Mislabelled pages, mixed topics and revisions |
| Text-only classifier | Low initial effort | Missing tags with strong textual evidence | Sparse headlines and unsupported languages |
| Publisher-specific joint rule | Depends on existing infrastructure | Section, policy, freshness and exact-event checks if implemented | Separate implementation and evidence collection per publisher |
| Shared contextual filter | Requires publisher integration | Consistent campaign constraints, trace, revision check and optional verified claim | Mapping effort, false exclusions, auction latency and commercial acceptance |

**Build or keep the local rule?** The reference publisher implementation ties the shared rule across the 16 live replay cases. If the local solution reaches the same quality at lower total cost, retain it. Measure incremental value through onboarding time, exception rate, consistency across templates and renewal intent. A standalone keyword classifier is insufficient differentiation.

## Operator journey

| Step | Today’s assumed workflow | Change in the proposed workflow |
|---|---|---|
| Book | Approve a creative, eligible inventory and price. | Record allowed topics, intent, sensitive contexts, excluded phrases and evidence requirement. |
| Preview | Inspect a fixed page or section. | Change copy, section, floor or policy. Explain exclusions before launch. |
| Publish | The content service publishes the article. | Ingest the revision and prepare its context off the auction path. |
| Serve | Existing policy, deal, pacing and auction logic select a winner. | Admit eligible candidates before allocation. Recheck the chosen revision before display. |
| Reconcile | Review aggregate delivery and handle exceptions manually. | Join an opportunity to the actual display and the reason for any cancellation or fallback. |

## Prioritisation and acceptance

Priority follows the cost of a wrong decision, the breadth of affected inventory and implementation dependency. A hold outranks an additional eligible bid. A simple rule ships before a learned classifier because it gives operators an inspectable control.

| Priority | Feature | Acceptance test |
|---|---|---|
| MVP | Advertiser campaign controls | Save a travel campaign at ₹185. Change its bid, intent and excluded phrases and see each affect eligibility. |
| MVP | Context and uncertainty | Separate a mobile review from a recipe, abstain on ambiguous text and suppress narrow bids when trusted section and confident text disagree. |
| MVP | Publisher restrictions | Unknown approval, missing content, editorial hold and emergency language block every paid bid. |
| MVP | Existing allocation | Apply the existing floor, send only eligible candidates and respect independent demand. A high incompatible bid cannot win. |
| MVP | Final check and decision receipt | A changed article can trigger one safe replacement. Removing approval results in no paid display. Export one final accounting outcome. |
| Conditional extension | Factual creative | A specific claim requires trusted current evidence. A withdrawn or stale event cannot qualify. No arbitrary article can certify a score. |
| Next | Calibrated models and broader coverage | Expand only after labelled holdouts show gains over partner metadata and maintain acceptable suitability. |
| Later | Self-service integrations across publishers and additional formats | Validate demand, format-specific controls, support cost and repeatability first. |

## Commercial and technical assumptions

1. The publisher can identify the version adjacent to a slot and provide a reliable hold signal. If it cannot, do not offer revision-dependent inventory.
2. At least one buyer values contextual placement enough to provide differentiated bids. Compare offers with the incumbent yield, including the cost of losing fill.
3. Existing consent, pacing, deal priority, format, billing and tracking remain in force. The prototype only simulates the eligibility and display path with equal-priority candidates.
4. Short English excerpts are suitable for an initial human-labelled study. Measure coverage by section, language and device. Unsupported pages fall back only where independently permitted.

## Discovery before spend

Ask two publishers for recent disputes, a sample of permitted revision histories and the existing targeting rule. With an advertiser, inspect accepted and excluded placements and agree on a qualified action and price. Run a timed operator task on both approaches, including reproducing a rejection. Confirm acceptable added latency with the serving owner. If the incidence or value of preventable errors is low, limit the investment to better logging.

The prototype stores one custom test campaign per session. Real contracts, publisher authentication, model hosting, live ads, billing, dashboards fed by real impressions and a live scoring licence remain outside this build.
