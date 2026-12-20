# Integration design and operating guide

[Documentation](README.md) / [Serving path](../contextsync/serving.py) / [Travel decision](../examples/travel.json) / [Live rule](../contextsync/engine.py)

**Boundary.** The Python application evaluates deterministic fixtures in memory. The following production integration is a proposal for a conventional ad server with an existing campaign index, mandatory policy checks, allocation, pacing, render tracking and billing. It assumes no access to any vendor’s private implementation.

## Where the check runs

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

### Responsibility split

| Component | What the demo runs | What the host would supply |
|---|---|---|
| Campaign configuration | One editable session campaign and six simulated buyers | Authenticated operators, approved assets, schedules, contract terms, spend and pricing |
| Ingest | Normalize the headline and excerpt. Reconcile a simulated section and risk policy. | CMS webhook, immutable revisions with a content version, publisher-specific taxonomy map and invalidation |
| Request | Resolve the current record, reject ineligible candidates, compare remaining equal-priority bids | Mandatory consent and policy, candidate index, deal precedence, actual auction, budgets and pacing |
| Display | Compare final state, cancel or replace once and export a decision with zero or one paid render | Trusted render callback, deduplication, viewability and contract-specific billing |
| Factual claims | An additional live example verifies an ordered event and an independent page record | Rights-cleared feed, event IDs, withdrawal propagation and external availability commitments |

Only the live extension depends on an external event feed. Missing score evidence must never stall an ordinary travel or phone request. The app computes on demand in memory. The cache and concurrency design below describes a production integration.

### Write path

* **Publisher.** On publication or correction, send a versioned summary record keyed by publisher, story, block and revision. Store language, normalized topic and intent, evidence strength, section, risk codes, editorial state, source update time and optional fact references. Map the slot to its adjacent summary. Never infer an event from another block or a link to a related article.
* **Topic classification.** Map the publisher taxonomy to approved campaign topics at ingest. A page intent classifier can suggest candidates for review when a trusted tag is absent. An inferred topic alone cannot establish a score. The page preview demonstrates a [small deterministic classifier](targeting.md). When publisher section and strong text disagree, withhold narrow ads. When the text is sparse and safe, the approved section can provide the label. The live replay uses previously resolved publisher labels. A new taxonomy version or revoked approval invalidates dependent cache entries.
* **Optional scoring source.** Normalize a rights-cleared feed to complete ordered snapshots per match, player and milestone. Store provider sequence, confirmation time, event ID and withdrawal state. Maintain a heartbeat timestamp independently from event time. A quiet match is different from a broken feed.
* **Ordering.** Ignore lower and duplicate sequences. Retain withdrawn IDs through the provider replay horizon plus the campaign window and clock margin. A new score after a reversal needs a new event ID. The example ledger assumes complete snapshots. With deltas, pause affected claims on a gap and resynchronize from an authoritative snapshot before resuming.
* **Ad operations.** Index approved creatives by publisher, slot, topic and campaign. Retain allowed intents, risk exclusions, excluded phrases, minimum evidence and the publisher floor. Precompute approved phrase flags on ingest or refresh them when a campaign changes. Avoid processing raw text during a real auction. Each precise variant declares the match, player, claim type, permitted window and bid. Preserve its link to the sponsor’s general alternative and its independent price. Confirm rights, campaign budget and suitability before activation.

### Request path

1. Resolve the version reference through server-side publisher records. Treat browser fields as references, never as authority for the score. Unknown page approval or an editorial hold suppresses all commercial creatives in this pilot.
2. Retain the existing slot, consent, format, budget, pacing, suitability, deal and priority checks. Filter by approved topic, intent, strength, risk and exclusions. Read cached records together within the serving deadline. Do not scrape or call a model in the auction.
3. Admit a precise message only for an allowed topic and slot, correct match and player, identical confirmed and disclosed event IDs, active approval, valid window and fresh heartbeat. A revoked event cannot re-enter.
4. Nominate one permitted sponsor variant. The general ad requires independent approval even if the precise creative failed. Rank against independent demand. Production preserves allocation terms. The simulator uses the highest equal-priority net CPM with stable ordering on a tie.
5. Just before render, compare the actual block revision with the chosen revision and check the latest editorial and scorer state. Cancel any stale winner. On a new approved revision, reclassify from the prepared record and pass eligible bids through allocation once if time remains. When only a fact is withdrawn, independently eligible general demand can still compete. Never rewrite a third-party ad or charge its price for a substitute.
6. Join the actual display outcome to the opportunity. Count one paid render at most. No score change generates a new impression. A later scorer correction triggers forward suppression and a separate audit of previous displays.

## Contract examples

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

### Proposed event contract

Use a new opaque opportunity ID per natural request. Keep a single billing key through retries. Join records on that ID, publisher ID, revision and rule version. Retain the minimum fields necessary for adjudication. No visitor ID is required for this join.

| Event | Produced when | Required evidence |
|---|---|---|
| `context_ready` | A revision is accepted | Story, revision, taxonomy version, section, risk class and source time |
| `eligibility_decided` | Candidate selection completes | Opportunity, reason counts, proposed variant, policy version and elapsed time |
| `render_checked` | A display proceeds or is cancelled | Final revision, hold status, optional active event ID, retry count and reason |
| `display_recorded` | The approved callback arrives | Idempotency key, actual variant, commercial status and contract price basis |
| `delivery_adjusted` | An impression is invalidated or credited | Original key, adjustment amount and adjudication reason |

A repeated receipt for the same opportunity cannot create another invoice. A later correction records an adjustment without altering what was known at first display. The prototype returns a JSON decision only. It does not emit this telemetry or implement a billing service.

## Failures and operator response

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

## Capacity and observability

Let peak slot volume be Q requests per second. Two record lookups per affected request imply at most 2Q logical reads before local coalescing or a retry. For a hypothetical 5,000 requests per second this is 10,000 reads per second. If 2% require a second read pair, budget 10,200. This is sizing arithmetic, not a throughput claim. Load-test the hot match key, stale invalidation, publisher outages and fallback path at a measured peak and at twice that peak.

Partition by match and replicate read-mostly event state near serving. Coalesce cache misses. Keep hard editorial stops available independently. Store the minimum permitted evidence with a retention policy agreed by the publisher. Restrict raw traces to authorized operators and report aggregates to buyers. No raw document, secret or user data belongs in application logs.

## Release and recovery

Run unit tests, verify the saved fixtures, exercise one integration in shadow mode and compare against the current policy. During pilot, page the serving owner on a severe claim mismatch. Disable contextual treatment by campaign or publisher, preserve hard policy filters and verify a return to the safe control. Disable fact-specific creatives independently if only the live source fails. Reconcile pending impressions. Re-enable on a small canary only after data, editorial and serving owners sign off. A switch back to a generic ad must never override an editorial hold.
