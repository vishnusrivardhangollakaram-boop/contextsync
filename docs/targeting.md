# Page context and campaign selection

[Documentation](README.md) / [Prototype](https://contextsync-cricket.streamlit.app/) / [Scoring code](../contextsync/topics.py)

**The decision.** A high bid buys access to an eligible opportunity. It does not make the ad relevant. ContextSync adds a candidate filter ahead of an existing allocation step and keeps the page revision available until display.

## How this fits the existing server

| Existing step | Change | Stable boundary |
|---|---|---|
| Campaign setup | Attach accepted topics, exclusions and optional factual requirements to approved creatives. | Existing deals, price terms, budgets and pacing remain authoritative. |
| Editorial publication | Normalize the title and the text near the slot, identify topic and safety signals, store a versioned record. | The ad request needs a reference to this record. No article body in the bid request. |
| Ad request | Resolve the block, filter by publisher rules and topic, then check any live claims. | Existing consent and inventory rules apply. Unknown approval cannot be bought through. |
| Allocation | Submit eligible candidates only. The demonstration uses equal-priority net CPM. | Production keeps its existing allocator and pricing terms. |
| Display | Recheck the block and any time-sensitive facts. Record the served outcome and reason. | A retry stays inside the original deadline and cannot generate a second billable impression. |

## Reproducible article examples

The **Page targeting** tab is an ingest preview and auction in one screen. The controlled fields on this screen are simulated publisher inputs. A publisher backend would supply approvals in production.

| Example | Evidence | Eligible at the default floor | Winner |
|---|---|---|---|
| Apple phone | phone and camera in the headline, battery, lens, screen and smartphone in the excerpt | Pocket Glass ₹165, Paper Club ₹90 | Mobile at ₹165 |
| Apple pie | pie and recipe in the headline, bake, fruit, cinnamon, butter and oven in the excerpt | Hearth ₹140, Paper Club ₹90 | Kitchen at ₹140 |
| Live cricket | century, cricket, runs and batter | Boundary ₹105, Paper Club ₹90 | General cricket at ₹105 |
| Ambiguous | Apple without corroborating topic evidence | Broad campaign only, if the page has independent approval | Paper Club at ₹90 |
| Sensitive | Injury flag | No paid ads | House message |

All values are synthetic CPMs in INR. Run Apple pie with a ₹150 floor. The phone bid exceeds the floor but fails the topic check. Neither eligible campaign clears the floor. The slot shows a publisher message.

### Topic scoring

1. Normalize the English title and adjacent excerpt to distinct lowercase alphabetic tokens. The token *apple* is intentionally neutral.
2. Count each supported term once. Give a headline term two points and a term appearing only in the excerpt one. Repetition cannot increase the score.
3. Require two distinct matched terms, a score of at least three and a two-point lead over the runner-up. Otherwise mark the topic unclear. These are transparent demonstration thresholds, not calibrated probabilities.
4. Enforce publisher approval and hard exclusions. Then evaluate each candidate’s topic and CPM floor. Only eligible bids enter the shared allocator.
5. For a fact-bearing creative, require the separate evidence described in the [integration design](integration.md). The words “one run short of a century” qualify a cricket topic. They can never authorize a century celebration.

The page preview and live replay share the same safety and allocation functions. They use two different input fixtures. Typed text never becomes authoritative sports evidence. The replay reads a structured CMS record plus an independent scoring ledger. In production the stored classification and displayed revision would be joined before the auction.

### Calibration before production

This small dictionary cannot reliably handle multilingual text, sarcasm, negation, breaking news or all unsafe content. Obtain a permitted labelled set across publishers, devices, topics and languages. Keep story revisions from the same article in one data split and reserve future fixtures for testing. Have independent editors label suitability and the exact claim visible beside the slot. Resolve disagreements before evaluating.

Measure per-topic precision and recall, incorrect exclusions, abstention rate, eligible reach and buyer-specific suitability errors. Compare the current system, curated rules and any candidate model on the same held-out stories. Adjust thresholds by the cost of false inclusion versus lost reach. Use the publisher taxonomy or a validated contextual service where available. A model can propose topic candidates off the serving path. Only approved evidence can certify a live fact.
