# ContextSync product documentation

**Recommendation.** Run a limited trial with a sports publisher that controls a live score summary and an adjacent display slot. Ask one buyer to quote a separate price for an approved century message. Keep existing general campaigns in the auction when the claim lacks evidence.

## Who needs this?

A publisher’s ad operations manager wants to sell a short-lived sponsorship without manually reconciling every tab with the score feed. A sponsor wants proof that the qualifying event was on the page. A reader wants to follow a match without an advertisement getting ahead of the story.

The untested assumptions are the frequency of conflicting displays, willingness to pay, access to rendered revisions and cost of integration. An interested sponsor and an editorial feed are both necessary. The first commercial decision is whether to fund a pilot.

## What the prototype demonstrates

| Moment | Available evidence | Appropriate action |
|---|---|---|
| Different tabs | [Reader A](../examples/delayed.json) has 99. [Reader B](../examples/current.json) has event E42. | Only B can receive the century claim. |
| Scorer correction | The scorer [withdraws E42](../examples/withdrawn.json) after a leg bye. | Block new claims, including when a duplicate confirmation arrives. |
| Later century | [E42 and E57](../examples/new_event.json) both describe 100 runs. | Require the exact event ID. |
| Stale feed | The heartbeat exceeds the configured limit. | Restrict demand to ads independently suitable for the page. |
| Injury | The publisher pauses commercial inventory. | Suppress all commercial bids, including general ads. |

The server can establish what a page displayed. It cannot establish that a reader noticed or understood the text.

## Decision rule

Check the publisher’s policy first. Find relevant campaigns from approved topic metadata. Resolve the exact match, player and event in the displayed summary and confirm it against an ordered feed before the auction. A final check at display catches changes during allocation. Only one variant from each sponsor competes.

The [decision logs](../examples/replay.csv) show every default decision. The [runnable code](../streamlit_app.py) also exposes a request builder for changes in topic, match, player, feed age, campaign window and editorial status.

## What would change the recommendation?

Do not build a shared service if a publisher already manages the same checks cheaply, cannot expose the adjacent revision, or cannot attract a premium. Before expanding, show positive incremental publisher revenue after costs, sustainable buyer outcomes and positive platform contribution. Track reader trust separately.
