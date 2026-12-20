# Evidence and competitive alternatives

[Documentation](README.md) / [Offline comparison](business-case.md)

Public product descriptions support a capability comparison. They do not establish comparative performance, prevalence of mismatched impressions, exclusivity or a buyer’s willingness to pay. The demonstration uses simplified policies, not replicas of these products.

## What already exists?

| Capability | Public evidence | Decision for this proposal |
|---|---|---|
| Page and keyword context | [Media.net publisher technology](https://www.media.net/support-pubs/), [advertiser products](https://www.media.net/advertiser) and [SELECT](https://www.media.net/select-curation-platform/) describe contextual targeting, ContextGraph and inventory planning. | Use available page intent and campaign filters. Add evidence about the revision beside a slot. |
| Creative selection and a broad fallback | [Google Ad Manager](https://support.google.com/admanager/answer/6222493) describes creative targeting. [Key-values](https://support.google.com/admanager/answer/188092?hl=en) allow custom publisher logic. | The strongest substitute is a publisher-built joint rule. A shared product must reduce setup, exception handling or evidence costs. |
| Live scoring triggers | [Genius Sports, Equativ and StackAdapt](https://www.geniussports.com/newsroom/genius-sports-and-equativ-bring-live-sports-moment-targeting-to-stackadapt/) describe sports data driving dynamic ad decisions. | A feed can be ahead of a delayed tab. Test both. |
| Ads attached to live-blog events | [Tickaroo](https://support.tickaroo.com/en/support/solutions/articles/5000897110-event-based-advertising-in-live-blogs) supports event-specific posts in sports templates. | The nearest web example. Focus on a persistent summary slot, revocation and actual auction eligibility. |
| Avoiding spoilers | [StreamLayer](https://docs.streamlayer.io/docs/ios_spoiler-prevention) synchronizes ad units to timestamped iOS video playback. | A web text revision needs a different source of truth. A timestamp cannot distinguish two separate centuries at 100. |
| Content freshness and suitability | [Mantis](https://mantis-aws.com/brand-safety-for-publishers/), [GumGum](https://gumgum.jira.com/wiki/spaces/VDC/pages/1708621865/Verity%2BDescription%2Bof%2BMethodology) and [IAS](https://integralads.com/insider/beyond-keywords-ai-driven-contextual-protection/) discuss editorial classification, expiry and contextual protection. | Keep safety independent from price and invalidate old evidence. Frequent URL recrawling cannot identify a particular rendered block. |

**Product hypothesis.** Ad operations could use one campaign rule to match a claim against the reader-visible text revision and an authoritative event, recheck it at display and resolve disputes from the same evidence. Public materials do not establish that this combination is unique. Build only where a common implementation beats the partner’s existing alternative.

## One optional test of changing context

* [Wisden, 8 June 2024](https://www.wisden.com/series/vitality-blast-2024/cricket-news/watch-ollie-pope-celebrates-maiden-t20-century-due-to-scoreboard-error-finishes-99-not-out) reported that Ollie Pope acknowledged what the stadium scoreboard indicated was a century. He finished on 99. This was a scoring display error. It was not an advertising incident. The Asha scenario is fictional and uses a different correction.
* [Social Samosa’s account of Swiggy’s 2025 IPL campaign](https://www.socialsamosa.com/indian-social-media-case-studies/how-swiggy-used-interactive-ctv-mobile-to-create-full-funnel-impact-10060074) describes live score integration and contextual messaging across connected TV and mobile. It shows a commercial use of live data in cricket. It does not validate a premium on web live blogs.

## What can we learn from public headlines?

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

## How this changes the proposal

Use the existing platform’s validated contextual attributes wherever they are available. Require a publisher-approved version for sensitive claims. An operator can apply one rule across approved placements and inspect why a bid was rejected. The strongest substitute is a publisher's own policy. A local exact-event implementation matches the 16 prepared outcomes. The product must prove operational savings or additional coverage without compromising quality.

## Evidence by slide

| Slide | Evidence |
|---|---|
| 1 | Product proposal. Illustrative reader photograph and product imagery are generated. Campaigns and prices are fictional. |
| 2 | [Headline audit](../examples/headlines.csv), [reference method](../evaluation/report.py) and the platform alternatives above. |
| 3 | Screens from the deployed [app](https://contextsync.streamlit.app/), [campaign logic](../contextsync/serving.py) and [travel trace](../examples/travel.json). |
| 4 | [Proposed integration](integration.md), [implemented policy](../contextsync/serving.py) and [changed revision](../examples/revision.json). |
| 5 | [Live fixtures](../contextsync/replay.py), [independent local alternative](../evaluation/report.py), [64 decisions](../examples/replay.csv) and [claims study](live.md). |
| 6 | [Assumptions and arithmetic](business-case.md) and [executable model](../contextsync/pilot.py). Synthetic prices, no realised lift. |
| 7 | [Proposed experiment and limits](business-case.md). No commercial traffic is involved. |

## Additional reading

The following index groups other public materials by relevance. These references do not provide the prices, thresholds or assumed rates used in this case.


### Publisher integration and bidding

* [Prebid · Media.net bidder documentation](https://docs.prebid.org/dev-docs/bidders/medianet.html)
* [Media.net · Publisher products](https://www.media.net/publishers/)
* [IAB Tech Lab · OpenRTB 2.6, section 3.2.16](https://github.com/InteractiveAdvertisingBureau/openrtb2.x/blob/main/2.6.md)
* [Media.net · Fetch partnership and measurement](https://www.media.net/press/media-dot-net-fetch-partnership)

### Context, curation and suitability

* [Seedtag · NeuroX](https://www.seedtag.com/the-neuro-contextual-exchange)
* [IAS · Quality Connect and campaign preferences](https://integralads.com/news/ias-launches-quality-connect-giving-publishers-greater-visibility-into-advertiser-campaign-preferences/)
* [OpenX · OpenXSelect](https://www.openx.com/openxselect/)
* [DoubleVerify · Contextual activation options](https://doubleverify.com/hubfs/content/DV_One-Sheet_Contextual-Solutions_2025.pdf#page=4)
* [PubMatic · Connect](https://pubmatic.com/news/pubmatic-launches-connect-to-streamline-data-activation-on-the-sell-side/)
* [Magnite · Contextual targeting](https://www.magnite.com/blog/staying-on-topic-with-contextual/)
* [Criteo · Contextual commerce](https://www.criteo.com/solutions/contextual-advertising/)
* [Verve · Testing fresh contextual inventory](https://verve.com/blog/36x-difference-best-contextual-targeting-advertising/)

### Editorial engagement

* [Chartbeat · Engagement on live blogs](https://chartbeat.com/resources/research/live-blogs-engaged-time-recirculation-and-traffic-sources/)
