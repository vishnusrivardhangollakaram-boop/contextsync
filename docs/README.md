# ContextSync • Product documentation

**Integrating contextual targeting into an existing ad server**

**[Read the full documentation on one page](ContextSync.md)** · [Seven-slide case](ContextSync.pdf) · [Open the working prototype](https://contextsync.streamlit.app/) · [Run the code](../README.md)

A high bid helps only after an ad qualifies. ContextSync checks the publisher’s approved page revision, topic, intent and suitability. It passes eligible campaigns into the existing auction and checks again before display. Time-sensitive creatives also require independent confirmation of their claims.

## Start here

| What to review | Where to find it |
|---|---|
| Users, assumptions, alternatives, MVP and feature priorities | [Product requirements](product.md) |
| Topic extraction, publisher metadata, campaign rules and examples | [Targeting specification](targeting.md) |
| Data flow, contracts, scale, privacy, failure modes and rollback | [Engineering design](integration.md) |
| Source links, competitor comparison, limitations and slide evidence | [Research](evidence.md) |
| Test design, unit economics, success criteria and experiment | [Business case](business-case.md) |
| Live-event replay, reach and commercial limits | [Optional live-content study](live.md) |
| Reproduction commands and the 90-second walkthrough | [Repository guide](../README.md) |

## What the publisher sees

| A recipe qualifies cookware | A travel guide qualifies a hotel |
|---|---|
| ![Hearth wins the apple pie page at ₹140 CPM.](images/cooking.jpg) | ![Lakehouse wins the Udaipur guide at ₹155 CPM before Wayfarer is activated.](images/travel.jpg) |

Both screenshots show the default catalogue before the custom campaign below.

## Walk through one decision

1. Open **Campaign builder** and save the sample Wayfarer campaign at ₹185 per thousand paid impressions. The advertiser requests travel pages with purchase intent.
2. In **Ad preview**, the Udaipur page meets those conditions. A ₹155 hotel ad and a ₹90 broad ad also qualify. The highest eligible bid wins under the demonstration’s equal priorities.
3. Set **CMS section** to Cooking. The trusted label and travel copy disagree. The server excludes topic-specific bids. A separately approved broad buyer can still compete.
4. Restore **No section** and set **Before display** to **New editorial hold**. Even a winning ₹185 campaign now earns zero. Download the JSON and inspect the final render count.

[Travel decision](../examples/travel.json) · [Edited story](../examples/revision.json) · [Blocked story](../examples/recall.json) · [Revoked fact](../examples/live_withdrawal.json)

## Recommendation

Run a shadow test on one publisher template with two categories. Compare against that publisher’s own safe rule. Increase exposure only if net yield, delivery integrity and buyer value improve at a viable cost. Live sports is an optional test of rapidly changing evidence.

| Evidence type | What is established |
|---|---|
| Working code | Editable articles, campaign controls, rule-based matching, a simulated auction, a final check and an exportable decision record |
| Exploratory test | The same rules identify 8 of 15 supported titles alone and 13 with search-excerpt signals. Inspect [the two misses](../examples/headlines.csv). |
| Simulation | The general placement model yields +₹0.65 per 1,000 at its default assumptions. Ten more no-fills bring it to −₹0.25. Both cases exceed the proposed fill-loss limit. |
| Still to validate | Publisher label quality, demand, campaign setup time, per-publisher integration effort, latency and financial impact in production |

This independent product proposal does not claim access to Media.net’s systems, customer records or advertising inventory.
