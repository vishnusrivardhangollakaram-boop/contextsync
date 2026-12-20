# Context and campaign decision specification

[Overview](README.md) / [Serving implementation](../contextsync/serving.py) / [Classifier](../contextsync/topics.py) / [Acceptance tests](../tests/test_serving.py)

**Operating principle.** Decide who is eligible before comparing prices. Keep an independently approved fallback. Cancel an invalid winning ad before it displays. Never count a cancellation as a paid impression.

## Inputs and trust

The publisher identifies a story, the adjacent slot and its current revision. A trusted content management system (CMS) can supply the section and approval state. The demonstration lets a reviewer simulate those inputs. A production adapter must resolve them on the server.

A buyer supplies approved copy, allowed topics, optional intent, a CPM bid, phrases to exclude, unsuitable environments and an optional strong-evidence requirement. Each custom campaign is a session-only test. The interface assumes approved, ordinary copy. Commercial review, authenticated editing, rights verification and structured factual creative approval remain production requirements.

## 1. Produce a context record on each edit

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

### Resolve the publisher section

| Text | Trusted section for this revision | Decision |
|---|---|---|
| Supported and unambiguous | Same or missing | Keep the text label. |
| Supported and unambiguous | Different | Abstain. Permit only suitable, independently approved broad demand. |
| Sparse or ambiguous | Available, no risk flag | Use the publisher label with moderate strength. |
| Unclear with a risk flag | Available | Do not promote the section to a targetable label. Check all exclusions. |
| Missing approval or emergency | Any | No paid ad, regardless of price. |

The demo joins a section only when supplied. The headline evaluation deliberately leaves it blank. A production system should compare a trusted-tag baseline against the combined policy and audit the rate of stale or incorrect section labels.

## 2. Filter, allocate and recheck

1. Resolve the approved record and mandatory publisher restrictions. Defer to existing consent, inventory, deal, pacing and budget controls in a real server.
2. Filter the candidates by topic, risk, exact excluded phrases, accepted intent and evidence strength. A page containing a relevant phrase can still be unsuitable.
3. If the creative makes a current factual claim, require a trusted attachment to the actual revision and a fresh matching external event. Only the unchanged **Live score** fixture has that binding. Free text cannot create one.
4. Apply the CPM floor. Admit at most one variant per sponsor. The demonstration chooses the highest eligible net CPM, breaking ties by catalogue order. A production integration keeps the current allocator.
5. On a changed article, resolve the new revision once. Clear any old section or fact binding. Recheck with the same floor and campaigns. An editorial stop or missing approval cancels commercial demand. A withdrawn fact may leave an ordinary topic ad eligible.
6. Report the actual display once. A request that started with no paid winner cannot become a second sale because the page changed. A subsequent update requires a new natural ad opportunity.

## 3. Reproduce the decisions

| Action | Expected default decision |
|---|---|
| Phone review / Apple pie | Pocket Glass ₹165 / Hearth ₹140. The phone bid cannot enter the recipe auction. |
| Pancakes | Cooking wins 10 points to 4 for cricket. “Batter” and “runs” are ambiguous. |
| Travel | Lakehouse ₹155. Save Wayfarer to win at ₹185. Add “lake hotels” as an exclusion and Lakehouse wins again. |
| Fitness | Stride ₹125 outranks broad demand at ₹90. |
| Recall | The fires cue stops all paid bids. Without an emergency cue, standard mobile demand still excludes recalls. |
| Ambiguous | Only Paper Club can bid. A ₹100 floor removes it. |
| Live score / scorer withdraws | A verified ₹180 creative gives way to a separately approved ₹105 ad. An editorial hold instead yields zero paid impressions. |

See [example decisions](../examples/) and the [live study](live.md). All bids are illustrative net INR per thousand impressions.

## Limits and calibration

A dictionary cannot reliably interpret multilingual stories, oblique references, sarcasm or every safety incident. The model can miss in-scope titles. Unsupported inputs must not become targeted through a default price. Use licensed, independently labelled content, hold out complete publishers and story families, and report precision, recall, reach and false exclusions by category. Require stronger evidence where false positives are costly. Collect human disagreement and calibrate a future model offline. Any such model proposes labels. Approval and factual verification stay separate.
