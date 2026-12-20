# Integration design and operating guide

[Documentation](README.md) / [Engine](../contextsync/engine.py) / [Decision example](../examples/current.json)

**Boundary.** The Python application evaluates deterministic fixtures in memory. The following production integration is a proposal for a conventional ad server with an existing campaign index, mandatory policy checks, allocation, pacing, render tracking and billing. It assumes no access to any vendor’s private implementation.

## Where the check runs

```mermaid
flowchart TD
  A["Publisher CMS"] --> B["Revision cache"]
  C["Scoring feed"] --> D["Ordered event ledger"]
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

### Write path

* **Publisher.** On publication or correction, send a versioned summary record keyed by publisher, story, block and revision. Store language, normalized topic, match, disclosed event references, editorial state and source update time. Map the slot to its adjacent summary. Never infer an event from another block or a link to a related article.
* **Topic classification.** Map the publisher taxonomy to approved campaign topics at ingest. A page intent classifier can suggest candidates for review when a trusted tag is absent. An inferred topic alone cannot establish a score. The page preview demonstrates a [small deterministic classifier](targeting.md). The live replay uses previously resolved publisher labels. A new taxonomy version or revoked approval invalidates dependent cache entries.
* **Scoring source.** Normalize a rights-cleared feed to complete ordered snapshots per match, player and milestone. Store provider sequence, confirmation time, event ID and withdrawal state. Maintain a heartbeat timestamp independently from event time. A quiet match is different from a broken feed.
* **Ordering.** Ignore lower and duplicate sequences. Retain withdrawn IDs through the provider replay horizon plus the campaign window and clock margin. A new score after a reversal needs a new event ID. The example ledger assumes complete snapshots. With deltas, pause affected claims on a gap and resynchronize from an authoritative snapshot before resuming.
* **Ad operations.** Index approved creatives by publisher, slot, topic and campaign. Each precise variant declares the match, player, claim type, permitted window and bid. Preserve its link to the sponsor’s general alternative and its independent price. Confirm rights, campaign budget and suitability before activation.

### Request path

1. Resolve the version reference through server-side publisher records. Treat browser fields as references, never as authority for the score. Unknown page approval or an editorial hold suppresses all commercial creatives in this pilot.
2. Retain the existing slot, consent, format, budget, pacing, suitability, deal and priority checks. Read cached records together within the serving deadline. Do not scrape or call a model in the auction.
3. Admit a precise message only for an allowed topic and slot, correct match and player, identical confirmed and disclosed event IDs, active approval, valid window and fresh heartbeat. A revoked event cannot re-enter.
4. Nominate one permitted sponsor variant. The general ad requires independent approval even if the precise creative failed. Rank against independent demand. Production preserves allocation terms. The simulator uses the highest equal-priority net CPM with stable ordering on a tie.
5. Just before render, compare the actual block revision with the chosen revision and check the latest editorial and scorer state. If a precise winner is stale, cancel it. Allow one retry on separately eligible general demand if the timeout permits. Never rewrite a third-party ad or charge its price for a substitute.
6. Join the actual display outcome to the opportunity. Count one paid render at most. No score change generates a new impression. A later scorer correction triggers forward suppression and a separate audit of previous displays.

## Contract examples

The following interface is illustrative. The prototype exports JSON traces without exposing a network service. These proposed names are private integration fields, outside any claim of standardized OpenRTB support.

| Input or output | Required fields | Owner |
|---|---|---|
| Revision reference | publisher, story, block or unambiguous slot mapping, revision | Publisher integration |
| Resolved summary | topic, match, disclosed fact IDs, approval, hold | Publisher editorial service |
| Scoring snapshot | match, event, player, kind, sequence, status, event time, heartbeat | Authorized scoring partner |
| Campaign | sponsor, claim, active period, restrictions, variant IDs and CPMs | Ad operations |
| Decision | rule version, eligible set, winner, price basis, reason and expiration | Serving team |
| Render receipt | single-use opportunity reference, actual revision, final state, rendered variant, final accounting outcome | Measurement team |

A sample request already carries a reference to the rendered block through the fixed pilot slot.

```json
{"publisher":"matchdesk","story":"live-M17","slot":"summary-1","revision":"r42"}
```

Compare the full [accepted request](../examples/current.json) with the [same page after a withdrawal](../examples/withdrawn.json). The request can remain identical while the authoritative state changes. The interface should use a unique opportunity reference for retries and billing. It should contain no viewer identifier, article text or user history.

## Failures and operator response

| Condition | Action at serving time | Recovery owner and signal |
|---|---|---|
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

Run unit tests, verify the saved fixtures, exercise one integration in shadow mode and compare against the current policy. During pilot, page the serving owner on a severe claim mismatch. Disable event targeting by campaign or publisher, preserve hard policy filters and verify that precise renders stop. Reconcile pending impressions. Re-enable on a small canary only after data, editorial and serving owners sign off. A switch back to a generic ad must never override an editorial hold.
