# Product requirements

[Documentation](README.md) / [Open the app](https://contextsync-cricket.streamlit.app/)

**Decision requested**  
Fund a time-boxed integration and an offline assessment. Start live traffic only if actual eligible inventory and a sponsor quote clear the commercial threshold. A single century is an excellent way to test correctness and a weak standalone product under the reference assumptions.

## General product scope

An existing ad server already knows prices, budgets and delivery priorities. The proposed addition would narrow eligible campaigns using publisher-approved page context. Ordinary ads need only suitable context and the existing checks. Fact-specific ads face a second check on the actual revision. See the [topic matcher and its limits](targeting.md). Live sports is the first pilot segment.

## Problem and customer

Live pages break a common shortcut. The URL identifies a story, while the reader sees a particular revision of a block. An ad can accurately quote the latest score and still reveal an update before the adjacent copy does. The opposite error occurs when a corrected fact survives on screen. The cost could include lost trust, manual corrections and buyer credits. Measure those costs before claiming a benefit.

| Participant | Job and failure | Evidence required |
|---|---|---|
| **Publisher ad operations, primary user** | Book a sponsor once, release the right variant and answer a disputed impression without assembling a timeline manually. | Reconstruct the last corrected live story with the operator. Time setup and exception handling. |
| Sponsor or agency, paying customer | Pay the premium only for a permitted moment. Preserve reach on ordinary sports coverage. | Collect separate prices, approved messages, proof requirements and thresholds for qualified actions. |
| Reader | Follow a match in the order the publisher presents it. | Test delayed and corrected versions with readers. Ask what happened and which content revealed it first. |
| Publisher editor | Pause every commercial message around an injury or other restriction. | Verify that the editor’s override propagates to cached opportunities and pending renders. |
| Platform team | Earn enough incremental fees to cover feed, engineering and support costs. | Estimate contribution after integration, ongoing service cost and displaced demand. |

These are proposed interviews and evidence requirements. No customer interviews, revenue tests or proprietary logs are claimed.

## Why this first segment?

Target publishers with repeated high-traffic live blogs, direct sponsorships, reliable structured updates, access to the summary beside a slot and editorial authority. A cricket century makes the gap between a correct number and the correct event easy to see. An evergreen story has less revision risk. A video stream needs player timing and rights. An open exchange may give the host no control over third-party creative variants. Those paths add dependencies before proving demand.

## Operator journey

| Step | Existing action | Pilot change | Failure response |
|---|---|---|---|
| Book | Agree sponsorship and price. | Declare match, player, milestone, campaign window and two approved creatives with individual prices. | Reject missing eligibility rules. Make general fallback opt-in. |
| Preview | Check creative and inventory forecasts. | Replay late, duplicated and revoked events against real page revisions. Estimate reach from eligible requests. | Narrow or decline a guarantee when evidence coverage is weak. |
| Activate | Run the normal ad slot. | Resolve approved editorial metadata, nominate one sponsor variant, then run the existing auction. | Leave unaffected demand in competition where allowed. |
| Display | Confirm that the slot rendered. | Recheck the revision, editorial policy and event. Log one actual outcome per opportunity. | Cancel a stale claim and permit at most one safe retry inside the existing deadline. |
| Reconcile | Report delivery and buyer exceptions. | Join rendered outcome to the winning rule, evidence versions and price. | Separate render-time errors from later corrections. Never treat a blocked bid as revenue saved. |

## Alternatives

| Criterion | General category | Page tag alone | Scorer alone | Publisher-specific joint rule | Shared ContextSync rule |
|---|---|---|---|---|---|
| Capture premium with a confirmed milestone | No | Yes | Yes | Yes | Yes |
| Protect a delayed tab | Avoids all claims | Yes | No | If implemented | Yes |
| Suppress a stale tab after a correction | Avoids all claims | No | Yes | If implemented | Yes |
| Make reusable evidence available across campaigns | No milestone evidence | Depends on implementation | Feed only | Publisher owns tooling | Proposed common trace |
| Incremental work | Lowest | Tag revision | Feed integration | Per-template engineering | Common rule plus partner integration |

A capable publisher could implement equivalent behavior with its current key-value system. Benchmark against that policy and its actual implementation cost. If it performs just as well at lower total cost, keep it. The simulated page tag is deliberately simple and does not represent the capabilities of a vendor product.

## Scope and acceptance

| Priority | Requirement | Acceptance check |
|---|---|---|
| Must | Extract a defensible topic from the page. | Separate phone reviews from recipes. On weak evidence, admit broad demand only if independently approved. Never bypass the floor. |
| Must | Map a display slot to a trusted page revision and topic. | Unverified page or editorial hold admits zero commercial ads. A safe off-topic page can admit independent demand. |
| Must | Match an approved claim to an active event. | Reject wrong match, player, milestone, expired window, missing disclosure, stale heartbeat and retired event IDs. |
| Must | Protect allocation integrity. | At most one variant per sponsor. The ₹90 independent campaign beats a ₹70 nominated creative. No silent price substitution. |
| Must | Handle a change before display. | Cancel the precise creative if the page changes or scorer retracts. A new hold overrides a fallback. Count at most one billable render. |
| Must | Provide an auditable reason and measure trade-offs. | Export a reproducible replay including every rejection category and compare the four policies on identical requests. |
| Should | Package multiple approved moments. | Deduplicate overlapping windows and test reach, buyer caps, brand fit and incremental setup cost. Only the inventory calculator models this today. |
| Later | Support additional sports and templates. | Require an authoritative event source, a fresh policy review and a separately viable commercial case. |

The prototype simulates a single directly managed slot. A real CMS adapter, feed license, publisher contracts, identity and consent systems, ad delivery, billing and scalable storage are outside the build. Generative copy, screen scraping and consumer profiling add risk without improving the exact-event check.

## Discovery and first sale

1. Ask two publisher operators to walk through their most recent score correction using the actual interface. Can the system reconstruct which revision was adjacent to the ad? How did they settle an exception?
2. Ask a sponsor to quote a general placement, one verified milestone and a package. Ask which outcome justifies each price, how to handle a withdrawn event and which player or team rights they hold.
3. Give the integration team a captured, permissioned timeline. Compare a simple publisher rule with a shared rule on effort, correctness, latency and auditability.
4. Offer a capped direct pilot with no guaranteed performance uplift. Invoice only verified paid renders on agreed terms. Scale to a multi-moment package only with demonstrated supply and buyer value.
