# ContextSync

**Adding contextual targeting to an existing ad server**

[Open the working prototype](https://contextsync-cricket.streamlit.app/) · [Read the seven-page case](ContextSync.pdf) · [Browse the source](../README.md)

A phone campaign should not win an apple pie recipe just because its bid is high. A cricket campaign can fit the subject yet reveal a century before the reader sees it. The same eligibility check handles both questions. First, is this topic suitable? Then, if the message makes a specific claim, does the displayed revision support it right now?

## Review guide

| What to examine | Where to look |
|---|---|
| Product decision, users, MVP and alternatives | [Product requirements](product.md) |
| Topic extraction, relevance, price floors and fallback | [Page targeting logic](targeting.md) |
| Integration flow, pipeline, example contracts and failure recovery | [Engineering design](integration.md) |
| Competing products and evidence by slide | [Research and sources](evidence.md) |
| Replay arithmetic, buyer economics and experiment design | [Business case](business-case.md) |
| Reproducible decisions and tests | [Sample traces](../examples/) and [test suite](../tests/) |

**Recommendation.** Reuse the server’s contextual data where it exists. Test the additional claim check on one live summary slot. Fund a broader release only if actual campaign inventory clears the price and cost threshold.

## Start with a normal page

In **Page targeting**, change the sample from a phone review to an apple pie recipe. The ₹165 mobile bid becomes ineligible. The ₹140 cooking ad can now compete with the ₹90 broad campaign. Change the publisher status to Unknown to block paid demand. The app uses a small transparent dictionary to make every decision inspectable.

The live blog is the harder case. An ordinary cricket ad needs a cricket topic. A claim about a specific century also needs the correct current event.

## Who needs this?

A publisher’s ad operations manager wants to sell a short-lived sponsorship without manually reconciling every tab with the score feed. A sponsor wants evidence that the qualifying event appeared beside its ad. A reader wants to follow a match without an advertisement getting ahead of the story.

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
