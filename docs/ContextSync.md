# ContextSync | Product and engineering documentation

**Integrating contextual targeting into an existing ad server**

[Read the seven-slide case](ContextSync.pdf) · [Open the working prototype](https://contextsync.streamlit.app/) · [Run the code](../README.md)

A high bid helps only after an ad qualifies. ContextSync checks the publisher’s approved page revision, topic, intent and suitability. It passes eligible campaigns into the existing auction and checks again before display. Time-sensitive creatives also require independent confirmation of their claims.

## Recommendation

Run a shadow test on one publisher template with two categories. Compare against that publisher’s own safe rule. Increase exposure only if net yield, delivery integrity and buyer value improve at a viable cost. Live sports is an optional test of rapidly changing evidence.

| Evidence type | What is established |
|---|---|
| Working code | Editable articles, campaign controls, rule-based matching, a simulated auction, a final check and an exportable decision record |
| Exploratory test | The same rules identify 8 of 15 supported titles alone and 13 with search-excerpt signals. Inspect [the two misses](../examples/headlines.csv). |
| Simulation | The general placement model yields +₹0.65 per 1,000 at its default assumptions. Ten more no-fills bring it to −₹0.25. Both cases exceed the proposed fill-loss limit. |
| Still to validate | Publisher label quality, demand, campaign setup time, per-publisher integration effort, latency and financial impact in production |

This independent product proposal does not claim access to Media.net’s systems, customer records or advertising inventory.

## Contents

| Section | What you can check |
|---|---|
| [Prototype walkthrough](#prototype-walkthrough) | Test a buyer’s campaign, a conflicting label and an editorial hold. |
| [Product requirements](#product-requirements) | Review the users, assumptions, alternatives and MVP acceptance criteria. |
| [Integration and data pipeline](#integration-and-data-pipeline) | Follow the path from a publisher edit through the auction, display and accounting. |
| [Targeting logic](#targeting-logic) | Inspect evidence thresholds, advertiser exclusions, fallbacks and worked decisions. |
| [Pilot economics and rollout](#pilot-economics-and-rollout) | Check revenue, lost fill, the control group and the conditions for expansion. |
| [Research and evidence](#research-and-evidence) | Compare public alternatives, inspect the 18-title test and trace each slide. |
| [Optional live content example](#optional-live-content-example) | See how a correction changes the eligibility of an ad that makes a factual claim. |
| [Reproducibility](#reproducibility) | Run the tests and regenerate the example decisions. |

## Prototype walkthrough

### What the publisher sees

| A recipe qualifies cookware | A travel guide qualifies a hotel |
|---|---|
| ![Hearth wins the apple pie page at ₹140 CPM.](images/cooking.jpg) | ![Lakehouse wins the Udaipur guide at ₹155 CPM before Wayfarer is activated.](images/travel.jpg) |

Both screenshots show the default catalogue before the custom campaign below.

### Follow one ad from campaign setup to display

1. Open **Campaign builder** and save the sample Wayfarer campaign at ₹185 per thousand paid impressions. The advertiser requests travel pages with purchase intent.
2. In **Ad preview**, the Udaipur page meets those conditions. A ₹155 hotel ad and a ₹90 broad ad also qualify. The highest eligible bid wins under the demonstration’s equal priorities.
3. Set **CMS section** to Cooking. The trusted label and travel copy disagree. The server excludes topic-specific bids. A separately approved broad buyer can still compete.
4. Restore **No section** and set **Before display** to **New editorial hold**. Even a winning ₹185 campaign now earns zero. Download the JSON and inspect the final render count.

[Travel decision](../examples/travel.json) · [Edited story](../examples/revision.json) · [Blocked story](../examples/recall.json) · [Revoked fact](../examples/live_withdrawal.json)

[Back to contents](#contents)

---

## Product requirements

**Decision requested**  
Approve one read-only integration with a publisher’s existing display server. Fund a paid pilot only if publisher and advertiser evidence clears the launch gates. The initial customer is an editorial publisher that sells direct campaigns across multiple sections and controls the ad slot beside its story.

### Why this problem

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

### Why this segment first?

Start with mobile reviews and travel guides on a single English article template. Both have explicit intent signals, adjacent text and buyers whose current campaigns can serve as controls. Collect independent examples before assuming either segment pays a premium. Cooking and fitness are useful cross-category tests. Cricket illustrates a harder case where the meaning of a slot depends on a current fact.

| Approach | Setup | What it handles | What remains exposed |
|---|---|---|---|
| Existing section key | Low if mapped | Stable sections with good metadata | Mislabelled pages, mixed topics and revisions |
| Text-only classifier | Low initial effort | Missing tags with strong textual evidence | Sparse headlines and unsupported languages |
| Publisher-specific joint rule | Depends on existing infrastructure | Section, policy, freshness and exact-event checks if implemented | Separate implementation and evidence collection per publisher |
| Shared contextual filter | Requires publisher integration | Consistent campaign constraints, trace, revision check and optional verified claim | Mapping effort, false exclusions, auction latency and commercial acceptance |

**Build or keep the local rule?** The reference publisher implementation ties the shared rule across the 16 live replay cases. If the local solution reaches the same quality at lower total cost, retain it. Measure incremental value through onboarding time, exception rate, consistency across templates and renewal intent. A standalone keyword classifier is insufficient differentiation.

### Operator journey

| Step | Today’s assumed workflow | Change in the proposed workflow |
|---|---|---|
| Book | Approve a creative, eligible inventory and price. | Record allowed topics, intent, sensitive contexts, excluded phrases and evidence requirement. |
| Preview | Inspect a fixed page or section. | Change copy, section, floor or policy. Explain exclusions before launch. |
| Publish | The content service publishes the article. | Ingest the revision and prepare its context off the auction path. |
| Serve | Existing policy, deal, pacing and auction logic select a winner. | Admit eligible candidates before allocation. Recheck the chosen revision before display. |
| Reconcile | Review aggregate delivery and handle exceptions manually. | Join an opportunity to the actual display and the reason for any cancellation or fallback. |

### Prioritisation and acceptance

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

### Commercial and technical assumptions

1. The publisher can identify the version adjacent to a slot and provide a reliable hold signal. If it cannot, do not offer revision-dependent inventory.
2. At least one buyer values contextual placement enough to provide differentiated bids. Compare offers with the incumbent yield, including the cost of losing fill.
3. Existing consent, pacing, deal priority, format, billing and tracking remain in force. The prototype only simulates the eligibility and display path with equal-priority candidates.
4. Short English excerpts are suitable for an initial human-labelled study. Measure coverage by section, language and device. Unsupported pages fall back only where independently permitted.

### Discovery before spend

Ask two publishers for recent disputes, a sample of permitted revision histories and the existing targeting rule. With an advertiser, inspect accepted and excluded placements and agree on a qualified action and price. Run a timed operator task on both approaches, including reproducing a rejection. Confirm acceptable added latency with the serving owner. If the incidence or value of preventable errors is low, limit the investment to better logging.

The prototype stores one custom test campaign per session. Real contracts, publisher authentication, model hosting, live ads, billing, dashboards fed by real impressions and a live scoring licence remain outside this build.

[Back to contents](#contents)

---

## Integration and data pipeline

**Boundary.** The Python application evaluates deterministic fixtures in memory. The following production integration is a proposal for a conventional ad server with an existing campaign index, mandatory policy checks, allocation, pacing, render tracking and billing. It assumes no access to any vendor’s private implementation.

### Where the check runs

```mermaid
flowchart TD
  A["Publisher CMS"] --> X["Resolve section, topic, intent and safety"]
  X --> B["Revision cache"]
  C["Optional verified source"] --> D["Ordered event ledger"]
  E["Approved creatives"] --> F["Campaign index"]
  G["Rendered block reference"] --> H["Existing hard filters"]
  B --> I["Resolve contextual eligibility"]
  D --> I
  F --> I
  H --> I
  I --> J["Existing allocation"]
  J --> K{"Still valid at display?"}
  K -->|Yes| L["Render once and record outcome"]
  K -->|No| M["Cancel and check safe demand once"]
  M --> N["Safe render or no fill"]
  N --> O["Reconcile actual delivery"]
  L --> O
```

#### Responsibility split

| Component | What the demo runs | What the host would supply |
|---|---|---|
| Campaign configuration | One editable session campaign and six simulated buyers | Authenticated operators, approved assets, schedules, contract terms, spend and pricing |
| Ingest | Normalize the headline and excerpt. Reconcile a simulated section and risk policy. | CMS webhook, immutable revisions with a content version, publisher-specific taxonomy map and invalidation |
| Request | Resolve the current record, reject ineligible candidates, compare remaining equal-priority bids | Mandatory consent and policy, candidate index, deal precedence, actual auction, budgets and pacing |
| Display | Compare final state, cancel or replace once and export a decision with zero or one paid render | Trusted render callback, deduplication, viewability and contract-specific billing |
| Factual claims | An additional live example verifies an ordered event and an independent page record | Rights-cleared feed, event IDs, withdrawal propagation and external availability commitments |

Only the live extension depends on an external event feed. Missing score evidence must never stall an ordinary travel or phone request. The app computes on demand in memory. The cache and concurrency design below describes a production integration.

#### Write path

* **Publisher.** On publication or correction, send a versioned summary record keyed by publisher, story, block and revision. Store language, normalized topic and intent, evidence strength, section, risk codes, editorial state, source update time and optional fact references. Map the slot to its adjacent summary. Never infer an event from another block or a link to a related article.
* **Topic classification.** Map the publisher taxonomy to approved campaign topics at ingest. A page intent classifier can suggest candidates for review when a trusted tag is absent. An inferred topic alone cannot establish a score. The page preview demonstrates a [small deterministic classifier](#targeting-logic). When publisher section and strong text disagree, withhold narrow ads. When the text is sparse and safe, the approved section can provide the label. The live replay uses previously resolved publisher labels. A new taxonomy version or revoked approval invalidates dependent cache entries.
* **Optional scoring source.** Normalize a rights-cleared feed to complete ordered snapshots per match, player and milestone. Store provider sequence, confirmation time, event ID and withdrawal state. Maintain a heartbeat timestamp independently from event time. A quiet match is different from a broken feed.
* **Ordering.** Ignore lower and duplicate sequences. Retain withdrawn IDs through the provider replay horizon plus the campaign window and clock margin. A new score after a reversal needs a new event ID. The example ledger assumes complete snapshots. With deltas, pause affected claims on a gap and resynchronize from an authoritative snapshot before resuming.
* **Ad operations.** Index approved creatives by publisher, slot, topic and campaign. Retain allowed intents, risk exclusions, excluded phrases, minimum evidence and the publisher floor. Precompute approved phrase flags on ingest or refresh them when a campaign changes. Avoid processing raw text during a real auction. Each precise variant declares the match, player, claim type, permitted window and bid. Preserve its link to the sponsor’s general alternative and its independent price. Confirm rights, campaign budget and suitability before activation.

#### Request path

1. Resolve the version reference through server-side publisher records. Treat browser fields as references, never as authority for the score. Unknown page approval or an editorial hold suppresses all commercial creatives in this pilot.
2. Retain the existing slot, consent, format, budget, pacing, suitability, deal and priority checks. Filter by approved topic, intent, strength, risk and exclusions. Read cached records together within the serving deadline. Do not scrape or call a model in the auction.
3. Admit a precise message only for an allowed topic and slot, correct match and player, identical confirmed and disclosed event IDs, active approval, valid window and fresh heartbeat. A revoked event cannot re-enter.
4. Nominate one permitted sponsor variant. The general ad requires independent approval even if the precise creative failed. Rank against independent demand. Production preserves allocation terms. The simulator uses the highest equal-priority net CPM with stable ordering on a tie.
5. Just before render, compare the actual block revision with the chosen revision and check the latest editorial and scorer state. Cancel any stale winner. On a new approved revision, reclassify from the prepared record and pass eligible bids through allocation once if time remains. When only a fact is withdrawn, independently eligible general demand can still compete. Never rewrite a third-party ad or charge its price for a substitute.
6. Join the actual display outcome to the opportunity. Count one paid render at most. No score change generates a new impression. A later scorer correction triggers forward suppression and a separate audit of previous displays.

### Contract examples

The following interface is illustrative. The prototype exports JSON traces without exposing a network service. These proposed names are private integration fields, outside any claim of standardized OpenRTB support.

| Input or output | Required fields | Owner |
|---|---|---|
| Revision reference | publisher, story, block or unambiguous slot mapping, revision | Publisher integration |
| Resolved summary | topic, intent, strength, risk, approval, hold, optional fact IDs | Publisher editorial service |
| Scoring snapshot | match, event, player, kind, sequence, status, event time, heartbeat | Authorized scoring partner |
| Campaign | sponsor, claim, active period, restrictions, variant IDs and CPMs | Ad operations |
| Decision | rule version, eligible set, winner, price basis, reason and expiration | Serving team |
| Render receipt | single-use opportunity reference, actual revision, final state, rendered variant, final accounting outcome | Measurement team |

For the [ordinary article example](../examples/travel.json), the server resolves Travel and Purchase, admits the ₹185, ₹155 and ₹90 bids, and records Wayfarer at the sample price. The [replacement example](../examples/revision.json) shows the initial mobile decision, a new cooking revision and exactly one paid display. The [hold](../examples/recall.json) returns a house placement with zero paid displays.

A request for the optional live example carries a reference to the rendered block through the fixed pilot slot.

```json
{"publisher":"matchdesk","story":"live-M17","slot":"summary-1","revision":"r42"}
```

Compare the full [accepted request](../examples/current.json) with the [same page after a withdrawal](../examples/withdrawn.json). The request can remain identical while the authoritative state changes. The interface should use a unique opportunity reference for retries and billing. It should contain no viewer identifier, article text or user history.

#### Proposed event contract

Use a new opaque opportunity ID per natural request. Keep a single billing key through retries. Join records on that ID, publisher ID, revision and rule version. Retain the minimum fields necessary for adjudication. No visitor ID is required for this join.

| Event | Produced when | Required evidence |
|---|---|---|
| `context_ready` | A revision is accepted | Story, revision, taxonomy version, section, risk class and source time |
| `eligibility_decided` | Candidate selection completes | Opportunity, reason counts, proposed variant, policy version and elapsed time |
| `render_checked` | A display proceeds or is cancelled | Final revision, hold status, optional active event ID, retry count and reason |
| `display_recorded` | The approved callback arrives | Idempotency key, actual variant, commercial status and contract price basis |
| `delivery_adjusted` | An impression is invalidated or credited | Original key, adjustment amount and adjudication reason |

A repeated receipt for the same opportunity cannot create another invoice. A later correction records an adjustment without altering what was known at first display. The prototype returns a JSON decision only. It does not emit this telemetry or implement a billing service.

### Failures and operator response

| Condition | Action at serving time | Recovery owner and signal |
|---|---|---|
| Conflicting publisher label | Suppress topic-specific bids. Check the general buyer separately. | Content team audits taxonomy mapping and label age. |
| Weak or unsupported text | Use trusted, safe section context if available. Otherwise abstain. | Taxonomy team reviews unserved categories and false positives. |
| Late event or duplicate | Keep highest valid sequence and recorded revocations. | Feed team checks ordering and replay counts. |
| Missing heartbeat, expired fact or changed player | Suppress precise ads. Evaluate allowed fallback demand. | Partner operations verifies freshness, match and rights. |
| Missing page or unsafe publisher state | No commercial ad. Use a permitted house message or leave blank. | Editor validates slot mapping and policy. |
| Event retracted during auction | Cancel pending claim, rerun a safe subset once if time remains. | Serving team checks duplicate charges and suppression delay. |
| Injury or sudden restriction | A current editorial hold overrides all paid campaigns. | Editor clears the hold only after editorial review. |
| Cache timeout or load spike | Stop precise selection at the latency budget. Preserve verified safe demand only. | Serving team checks cache misses and tail latency. |
| User already saw an ad before a correction | Preserve the original evidence and audit later reversals separately. | Revenue operations applies contract-specific credits. |

### Capacity and observability

Let peak slot volume be Q requests per second. Two record lookups per affected request imply at most 2Q logical reads before local coalescing or a retry. For a hypothetical 5,000 requests per second this is 10,000 reads per second. If 2% require a second read pair, budget 10,200. This is sizing arithmetic, not a throughput claim. Load-test the hot match key, stale invalidation, publisher outages and fallback path at a measured peak and at twice that peak.

Partition by match and replicate read-mostly event state near serving. Coalesce cache misses. Keep hard editorial stops available independently. Store the minimum permitted evidence with a retention policy agreed by the publisher. Restrict raw traces to authorized operators and report aggregates to buyers. No raw document, secret or user data belongs in application logs.

### Release and recovery

Run unit tests, verify the saved fixtures, exercise one integration in shadow mode and compare against the current policy. During pilot, page the serving owner on a severe claim mismatch. Disable contextual treatment by campaign or publisher, preserve hard policy filters and verify a return to the safe control. Disable fact-specific creatives independently if only the live source fails. Reconcile pending impressions. Re-enable on a small canary only after data, editorial and serving owners sign off. A switch back to a generic ad must never override an editorial hold.

[Back to contents](#contents)

---

## Targeting logic

**Operating principle.** Decide who is eligible before comparing prices. Keep an independently approved fallback. Cancel an invalid winning ad before it displays. Never count a cancellation as a paid impression.

### Inputs and trust

The publisher identifies a story, the adjacent slot and its current revision. A trusted content management system (CMS) can supply the section and approval state. The demonstration lets a reviewer simulate those inputs. A production adapter must resolve them on the server.

A buyer supplies approved copy, allowed topics, optional intent, a CPM bid, phrases to exclude, unsuitable environments and an optional strong-evidence requirement. Each custom campaign is a session-only test. The interface assumes approved, ordinary copy. Commercial review, authenticated editing, rights verification and structured factual creative approval remain production requirements.

### 1. Produce a context record on each edit

The demonstration uses transparent English rules to expose decisions and failure modes. Replace the dictionary with validated publisher or platform signals when available. Keep the exclusion and allocation logic independent of the classifier.

| Signal | Rule |
|---|---|
| Terms | Lowercase alphabetic and numeric tokens. Each distinct term counts twice in the headline or once in the adjacent excerpt. Repetition contributes nothing. |
| Phrases | Each distinct supported phrase adds three points. “Pancake batter” supports cooking. A bare “Apple” carries no topic score. |
| Anchors | A category with at least one specific anchor gains one point. A single anchor or a known phrase can corroborate a topic. Other candidates need two distinct terms. |
| Ambiguity | Require at least three points and a lead of two. Sports words such as “batter” and “runs” alone cannot authorise cricket. Political language suppresses narrow matching. |
| Strength | Strong requires six points and a lead of three. Other accepted labels are moderate. These are rule tiers, not probabilities. |
| Intent | Recognise purchase, news, instructional and research cues in that order. Otherwise label the page General. Intent is inferred from the content, never from the visitor’s history. |
| Suitability | Emergency language is a hard stop. Recall, disruption and political cues can trigger additional advertiser exclusions. Explicitly negated injury phrases have limited handling. |

#### Resolve the publisher section

| Text | Trusted section for this revision | Decision |
|---|---|---|
| Supported and unambiguous | Same or missing | Keep the text label. |
| Supported and unambiguous | Different | Abstain. Permit only suitable, independently approved broad demand. |
| Sparse or ambiguous | Available, no risk flag | Use the publisher label with moderate strength. |
| Unclear with a risk flag | Available | Do not promote the section to a targetable label. Check all exclusions. |
| Missing approval or emergency | Any | No paid ad, regardless of price. |

The demo joins a section only when supplied. The headline evaluation deliberately leaves it blank. A production system should compare a trusted-tag baseline against the combined policy and audit the rate of stale or incorrect section labels.

### 2. Filter, allocate and recheck

1. Resolve the approved record and mandatory publisher restrictions. Defer to existing consent, inventory, deal, pacing and budget controls in a real server.
2. Filter the candidates by topic, risk, exact excluded phrases, accepted intent and evidence strength. A page containing a relevant phrase can still be unsuitable.
3. If the creative makes a current factual claim, require a trusted attachment to the actual revision and a fresh matching external event. Only the unchanged **Live score** fixture has that binding. Free text cannot create one.
4. Apply the CPM floor. Admit at most one variant per sponsor. The demonstration chooses the highest eligible net CPM, breaking ties by catalogue order. A production integration keeps the current allocator.
5. On a changed article, resolve the new revision once. Clear any old section or fact binding. Recheck with the same floor and campaigns. An editorial stop or missing approval cancels commercial demand. A withdrawn fact may leave an ordinary topic ad eligible.
6. Report the actual display once. A request that started with no paid winner cannot become a second sale because the page changed. A subsequent update requires a new natural ad opportunity.

### 3. Reproduce the decisions

| Action | Expected default decision |
|---|---|
| Phone review / Apple pie | Pocket Glass ₹165 / Hearth ₹140. The phone bid cannot enter the recipe auction. |
| Pancakes | Cooking wins 10 points to 4 for cricket. “Batter” and “runs” are ambiguous. |
| Travel | Lakehouse ₹155. Save Wayfarer to win at ₹185. Add “lake hotels” as an exclusion and Lakehouse wins again. |
| Fitness | Stride ₹125 outranks broad demand at ₹90. |
| Recall | The fires cue stops all paid bids. Without an emergency cue, standard mobile demand still excludes recalls. |
| Ambiguous | Only Paper Club can bid. A ₹100 floor removes it. |
| Live score / scorer withdraws | A verified ₹180 creative gives way to a separately approved ₹105 ad. An editorial hold instead yields zero paid impressions. |

See [example decisions](../examples/) and the [live study](#optional-live-content-example). All bids are illustrative net INR per thousand impressions.

### Limits and calibration

A dictionary cannot reliably interpret multilingual stories, oblique references, sarcasm or every safety incident. The model can miss in-scope titles. Unsupported inputs must not become targeted through a default price. Use licensed, independently labelled content, hold out complete publishers and story families, and report precision, recall, reach and false exclusions by category. Require stronger evidence where false positives are costly. Collect human disagreement and calibrate a future model offline. Any such model proposes labels. Approval and factual verification stay separate.

[Back to contents](#contents)

---

## Pilot economics and rollout

**Decision today**  
Authorise a shadow test. The example earns a positive net amount and still fails the proposed fill guardrail. Do not expand until a controlled test supports the economics and protects readers and buyers.

### Define the unit before measuring

The primary outcome is incremental net publisher revenue per 1,000 eligible ad opportunities. Assign the opportunity before the contextual rule runs. Count every request in scope, including holds, failed lookups, timeouts and no-fills. A second check or a safe retry does not generate another opportunity.

**Net yield** = 1,000 × (actual publisher receipts after credits − incremental publisher costs) ÷ in-scope opportunities. Calculate the treatment and control ratios separately, then subtract. Use realised receipts, not submitted bids. The simulator treats a winning equal-priority CPM as net price. Existing production pricing remains authoritative.

### Worked example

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

This is sensitivity analysis. A single forecast does not establish demand. Use the publisher’s true control yield, eligible traffic, price distribution, displaced bids, contract costs and fill rate before setting terms. Do not infer annual revenue from the illustration. The [live study](#optional-live-content-example) has its own inventory, bids and control. Its results must never be combined with these figures.

### Who benefits and who bears cost?

| Participant | Value to verify | Measurement |
|---|---|---|
| Publisher | More realised value without excessive unsold inventory | Net yield, paid fill and credits by section |
| Advertiser | More suitable placements at an acceptable price | Qualified actions per 1,000 renders, cost per qualified action, dispute rate and renewal intent |
| Reader | Fewer irrelevant or inappropriate messages | Blind relevance labels, complaints per 10,000 rendered ads, continued reading after the slot |
| Platform | Reuse and retained revenue exceed incremental costs | Change in retained fees less incremental delivery, licensing, integration, support and credits |
| Ad operations | Less setup and investigation work | Median minutes per accepted setup and dispute, errors per campaign, operator overrides |

Define a qualified action with the buyer before testing, for example an approved product detail visit. Only measure actions under the appropriate permissions. Do not equate publisher revenue with platform revenue or double count a platform fee already deducted from publisher receipts.

### Evidence ladder

**1. Offline study.** Sample supported and unsupported publisher sections, ordinary and sensitive topics, mixed signals, corrections and stale labels. Two reviewers independently label topic, commercial suitability and action. Adjudicate disagreement. Keep all revisions of a story together and hold out publishers, languages and future dates. Compare the local production policy, text-only rules and combined policy on identical inputs.

Report precision (correct targeted decisions / all targeted decisions), recall (correct targeted decisions / in-scope labelled examples), abstention rate and incorrect exclusions. Also report the share of eligible losing bids, separating price losses from policy blocks. Include a confusion table and inspect failures by category. The [18-title exercise](#research-and-evidence) demonstrates the method only. It cannot set deployment thresholds.

**2. Shadow traffic.** Run decisions beside current delivery without changing billable ads. Replay actual traffic at peak and twice peak. Estimate baseline variance, exposure, commercial effect size, setup effort and incremental latency. Record missing-revision and hold rates. Stop if a cheaper local rule performs just as well or rights and permissions are unavailable.

**3. Randomised exposure.** Start with one slot on mobile reviews and travel guides. Define eligible pages, slot formats and approval paths before assignment. Enrol a proposed 5% of eligible page loads, split equally by arm within publisher, section and device. Keep a page load in one arm. Control uses the safest existing publisher rule. Treatment adds the context filter and final check. Preserve creative, floor, budget and deal terms. Partition pacing and spend to prevent one arm consuming the other arm’s allocation.

**4. Inference.** Prespecify a minimum commercially worthwhile gain, test horizon and stop rules before exposure. Use pilot variance to size for 80% power at two-sided 5% significance. Estimate the difference of ratios by resampling stories and page loads within stories. Check sample ratios, exposure completeness and concentration in a few articles. Cover a full business cycle and the planned sample. Avoid early stops on positive interim results. For a live extension, use match-level clusters spanning independent matches.

### Release and stop rules

| Signal | Proposed decision | Owner |
|---|---|---|
| Severe confirmed suitability breach, commercial render on hold or duplicate charge | Immediately disable affected targeting, verify suppression and reconcile delivery | Serving on-call and editorial |
| Added p95 latency exceeds 5 ms or paid fill falls by more than 0.5 percentage points | Freeze expansion and diagnose cache, timeout and exclusions | Serving and yield teams |
| Reader impact or buyer performance outside pre-agreed tolerance | Pause the affected segment. Investigate complaints and buyer economics before resuming. | Publisher research and sales |
| Positive net yield estimate with wide uncertainty | Do not expand. Review power and costs at the planned decision point. | Experiment owner |
| Positive lower 95% bound, commercially meaningful gain, better audited relevance, positive platform contribution and intact safeguards | Expand to 25%, then 50%, repeating the same checks | Product, finance and publisher |

These are proposed decision rules. The partner must agree latency, reader and buyer thresholds before any commercial exposure. If safe broad demand is unavailable, leave the slot empty or use an allowed house message. Preserve the existing publisher hold even during rollback.

[Back to contents](#contents)

---

## Research and evidence

Public product descriptions support a capability comparison. They do not establish comparative performance, prevalence of mismatched impressions, exclusivity or a buyer’s willingness to pay. The demonstration uses simplified policies, not replicas of these products.

### What already exists?

| Capability | Public evidence | Decision for this proposal |
|---|---|---|
| Page and keyword context | [Media.net publisher technology](https://www.media.net/support-pubs/), [advertiser products](https://www.media.net/advertiser) and [SELECT](https://www.media.net/select-curation-platform/) describe contextual targeting, ContextGraph and inventory planning. | Use available page intent and campaign filters. Add evidence about the revision beside a slot. |
| Creative selection and a broad fallback | [Google Ad Manager](https://support.google.com/admanager/answer/6222493) describes creative targeting. [Key-values](https://support.google.com/admanager/answer/188092?hl=en) allow custom publisher logic. | The strongest substitute is a publisher-built joint rule. A shared product must reduce setup, exception handling or evidence costs. |
| Live scoring triggers | [Genius Sports, Equativ and StackAdapt](https://www.geniussports.com/newsroom/genius-sports-and-equativ-bring-live-sports-moment-targeting-to-stackadapt/) describe sports data driving dynamic ad decisions. | A feed can be ahead of a delayed tab. Test both. |
| Ads attached to live-blog events | [Tickaroo](https://support.tickaroo.com/en/support/solutions/articles/5000897110-event-based-advertising-in-live-blogs) supports event-specific posts in sports templates. | The nearest web example. Focus on a persistent summary slot, revocation and actual auction eligibility. |
| Avoiding spoilers | [StreamLayer](https://docs.streamlayer.io/docs/ios_spoiler-prevention) synchronizes ad units to timestamped iOS video playback. | A web text revision needs a different source of truth. A timestamp cannot distinguish two separate centuries at 100. |
| Content freshness and suitability | [Mantis](https://mantis-aws.com/brand-safety-for-publishers/), [GumGum](https://gumgum.jira.com/wiki/spaces/VDC/pages/1708621865/Verity%2BDescription%2Bof%2BMethodology) and [IAS](https://integralads.com/insider/beyond-keywords-ai-driven-contextual-protection/) discuss editorial classification, expiry and contextual protection. | Keep safety independent from price and invalidate old evidence. Frequent URL recrawling cannot identify a particular rendered block. |

**Product hypothesis.** Ad operations could use one campaign rule to match a claim against the reader-visible text revision and an authoritative event, recheck it at display and resolve disputes from the same evidence. Public materials do not establish that this combination is unique. Build only where a common implementation beats the partner’s existing alternative.

### One optional test of changing context

* [Wisden, 8 June 2024](https://www.wisden.com/series/vitality-blast-2024/cricket-news/watch-ollie-pope-celebrates-maiden-t20-century-due-to-scoreboard-error-finishes-99-not-out) reported that Ollie Pope acknowledged what the stadium scoreboard indicated was a century. He finished on 99. This was a scoring display error. It was not an advertising incident. The Asha scenario is fictional and uses a different correction.
* [Social Samosa’s account of Swiggy’s 2025 IPL campaign](https://www.socialsamosa.com/indian-social-media-case-studies/how-swiggy-used-interactive-ctv-mobile-to-create-full-funnel-impact-10060074) describes live score integration and contextual messaging across connected TV and mobile. It shows a commercial use of live data in cricket. It does not validate a premium on web live blogs.

### What can we learn from public headlines?

The [input manifest](../evaluation/headlines.json) records each query, source link, title, reference category and extracted terms. The [row-level output](../examples/headlines.csv) records all three passes. Run `python -m evaluation.report` to recompute them offline.

**Selection.** The revised rules were fixed before collecting headlines. Six groups use three domain-specific queries each. We took the first returned title per query and stripped the publisher suffix. The query group supplies the reference topic. Off-topic searches cover space, books and art. No URL, query, target label or price enters the classifier.

**Paired check.** First classify the title alone. For the same result, collect up to 120 whitespace-separated tokens of the returned search excerpt after removing the search-tool header, query and URL. Keep only new matched terms and phrases from the frozen dictionaries. Replay these features at body weight with a non-matching separator to avoid inventing phrases. This preserves the topic scores of the extracted text on all 18 rows. No article bodies are stored. A result snippet is an imperfect proxy for the text beside a placement.

| Reference category | Items | Earlier rules, title | Current rules, title | Same rules with excerpt |
|---|---:|---:|---:|---:|
| Mobile | 3 | 1 | 3 | 3 |
| Cooking | 3 | 0 | 1 | 3 |
| Travel | 3 | 0 | 1 | 2 |
| Fitness | 3 | 0 | 2 | 3 |
| Cricket | 3 | 0 | 1 | 2 |
| Correct in scope | 15 | **1** | **8** | **13** |
| Correctly declined outside scope | 3 | 3 | 3 | 3 |

The paired comparison recovers five additional titles. The Italy guide and the Australia–India series report remain unclear. All other in-scope assignments match the reference groups. The earlier rules support only three categories, so the most informative comparison is the final two columns using the same rules.

**Limits.** This convenience sample includes collection pages. Query-dependent snippets may cue the intended topic, labels have no independent adjudication and the domains were purposively selected. Do not infer production accuracy, commercial value or safety from these numbers. Repeat with actual slot text, independently labelled publisher pages and a separate untouched holdout. Audit metadata and decline narrow bids on uncertain pages.

### How this changes the proposal

Use the existing platform’s validated contextual attributes wherever they are available. Require a publisher-approved version for sensitive claims. An operator can apply one rule across approved placements and inspect why a bid was rejected. The strongest substitute is a publisher's own policy. A local exact-event implementation matches the 16 prepared outcomes. The product must prove operational savings or additional coverage without compromising quality.

### Evidence by slide

| Slide | Evidence |
|---|---|
| 1 | Product proposal. Illustrative reader photograph and product imagery are generated. Campaigns and prices are fictional. |
| 2 | [Headline audit](../examples/headlines.csv), [reference method](../evaluation/report.py) and the platform alternatives above. |
| 3 | Screens from the deployed [app](https://contextsync.streamlit.app/), [campaign logic](../contextsync/serving.py) and [travel trace](../examples/travel.json). |
| 4 | [Proposed integration](#integration-and-data-pipeline), [implemented policy](../contextsync/serving.py) and [changed revision](../examples/revision.json). |
| 5 | [Live fixtures](../contextsync/replay.py), [independent local alternative](../evaluation/report.py), [64 decisions](../examples/replay.csv) and [claims study](#optional-live-content-example). |
| 6 | [Assumptions and arithmetic](#pilot-economics-and-rollout) and [executable model](../contextsync/pilot.py). Synthetic prices, no realised lift. |
| 7 | [Proposed experiment and limits](#pilot-economics-and-rollout). No commercial traffic is involved. |

### Additional reading

The following index groups other public materials by relevance. These references do not provide the prices, thresholds or assumed rates used in this case.


#### Publisher integration and bidding

* [Prebid · Media.net bidder documentation](https://docs.prebid.org/dev-docs/bidders/medianet.html)
* [Media.net · Publisher products](https://www.media.net/publishers/)
* [IAB Tech Lab · OpenRTB 2.6, section 3.2.16](https://github.com/InteractiveAdvertisingBureau/openrtb2.x/blob/main/2.6.md)
* [Media.net · Fetch partnership and measurement](https://www.media.net/press/media-dot-net-fetch-partnership)

#### Context, curation and suitability

* [Seedtag · NeuroX](https://www.seedtag.com/the-neuro-contextual-exchange)
* [IAS · Quality Connect and campaign preferences](https://integralads.com/news/ias-launches-quality-connect-giving-publishers-greater-visibility-into-advertiser-campaign-preferences/)
* [OpenX · OpenXSelect](https://www.openx.com/openxselect/)
* [DoubleVerify · Contextual activation options](https://doubleverify.com/hubfs/content/DV_One-Sheet_Contextual-Solutions_2025.pdf#page=4)
* [PubMatic · Connect](https://pubmatic.com/news/pubmatic-launches-connect-to-streamline-data-activation-on-the-sell-side/)
* [Magnite · Contextual targeting](https://www.magnite.com/blog/staying-on-topic-with-contextual/)
* [Criteo · Contextual commerce](https://www.criteo.com/solutions/contextual-advertising/)
* [Verve · Testing fresh contextual inventory](https://verve.com/blog/36x-difference-best-contextual-targeting-advertising/)

#### Editorial engagement

* [Chartbeat · Engagement on live blogs](https://chartbeat.com/resources/research/live-blogs-engaged-time-recirculation-and-traffic-sources/)

[Back to contents](#contents)

---

## Optional live content example

![Two versions of a live page both show 100. Only the page with current event E57 receives the claim.](images/events.jpg)

### What earns a premium?

A direct sponsor quotes a general cricket ad and an event-specific message separately. A buyer gets evidence of the adjacent revision and active fact at display. The publisher can show its ordinary approved ad when the claim fails. Media.net could retain its contracted share or charge for verified placements if the partner agrees. Price discovery precedes a commercial launch.

For this extension, consider **a package of separately approved moments**. A lone century is a useful technical test. It may occur rarely and have very little inventory. Do not guarantee delivery from the maximum number of matches or from total cricket page views.

### Three different questions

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

The hypothetical 100-win mix gives +4.95% relative to ₹105. It requires substantial supply. The next question is whether it exists.

### 3. Reachable inventory

Assume a 180-minute live blog with 1,000 requests, a 120-second window per approved event, 80% page agreement conditional on an in-window request and a 75% paid win rate conditional on agreement. For W non-overlapping windows, covered time T = W × 120 seconds. Let B be the ratio of the request rate inside windows to the rate outside them.

```text
In-window share = B × T / (10,800 − T + B × T)
Expected premium wins = 1,000 × in-window share × 0.80 × 0.75
```

At uniform traffic, one qualifying century yields 11.1 in-window requests, 8.9 aligned pages and 6.7 expected paid wins. With the same commercial assumptions it **loses ₹1.80** per 1,000. Five distinct eligible windows yield 33.3 expected wins and **gain ₹0.20**. Four lose ₹0.30. These fractional expectations use unrounded values. The one-window estimate already assumes the milestone actually occurs. Matches with none further dilute returns.

A package adds its own creative, rights and coordination costs. Even ₹0.20 more expense per 1,000 consumes the illustrated gain. Measure the union of qualifying time intervals without double counting. Weight by actual natural requests and actual paid wins. Never increase ad refresh frequency to reach the threshold.


### 4. Compare a credible alternative

Give the publisher the same prepared page, ordered scorer evidence, standard approval and default prices. A rule that checks whether both sources report a century still makes one error when two different events show the same score. Adding the exact event ID removes it on these inputs.

| Method | Conflicts | Same price as ContextSync | Gross |
|---|---:|---:|---:|
| Local milestone flag | 1 | 15 / 16 | ₹1.845 |
| Local exact event | 0 | 16 / 16 | ₹1.770 |
| ContextSync | 0 | 16 / 16 | ₹1.770 |

The [comparison](../evaluation/report.py) is deliberately limited to one match, player and milestone. Its input ledger has already resolved ordering and withdrawals. This tie establishes no product moat or superiority. Measure engineering hours, setup time, exception handling and how often reusable evidence resolves a real dispute. Prefer the local implementation if it is safe and cheaper.

### 5. Reproduce the example

In **Ad preview**, choose Live score and then Scorer withdraws. Under **Live updates**, try Split view, Correction and New century. The controls change the sponsorship bid, freshness limit, approval window and fallback. The live subsection of **Pilot economics** uses the same bid and duration. It asks for page alignment and paid-win rates separately because the equal-weight replay cannot estimate traffic incidence. The phase-one general pilot has a separate control and denominator.

A production agreement needs rights-cleared match data, creative approvals, a definition of which corrections trigger credits and a policy for embargoed or sensitive events. Avoid guaranteeing a number of premium impressions until measured supply supports it. Cap the pilot and apply the [general safeguards](#pilot-economics-and-rollout).

[Back to contents](#contents)

---

## Reproducibility

### Run locally

Use Python 3.12 or newer. The local suite was run on Python 3.12. No API keys, feed credentials or model downloads are needed.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

On Windows PowerShell use `.venv\Scripts\Activate.ps1`. The cloud entry point is `streamlit_app.py` on branch `main`.

### Reproduce the evidence

```bash
python -m unittest discover -s tests -v
python -m evaluation.report
python -m examples.export
git diff --exit-code -- examples/
```

The tests include 3,936 publisher combinations and 7,680 live-event combinations. The exported [travel auction](../examples/travel.json), [recall](../examples/recall.json), [revision change](../examples/revision.json) and [withdrawal](../examples/live_withdrawal.json) are deterministic examples. The separate [64-row replay](../examples/replay.csv) compares four live policies.

[Source code and repository guide](../README.md) · [Tests](../tests/) · [Saved decisions](../examples/)

[Back to contents](#contents)
