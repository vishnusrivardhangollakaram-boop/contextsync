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

## Why cricket is a useful test

* [Wisden, 8 June 2024](https://www.wisden.com/series/vitality-blast-2024/cricket-news/watch-ollie-pope-celebrates-maiden-t20-century-due-to-scoreboard-error-finishes-99-not-out) reported that Ollie Pope acknowledged what the stadium scoreboard indicated was a century. He finished on 99. This was a scoring display error. It was not an advertising incident. The Asha scenario is fictional and uses a different correction.
* [Social Samosa’s account of Swiggy’s 2025 IPL campaign](https://www.socialsamosa.com/indian-social-media-case-studies/how-swiggy-used-interactive-ctv-mobile-to-create-full-funnel-impact-10060074) describes live score integration and contextual messaging across connected TV and mobile. It shows a commercial use of live data in cricket. It does not validate a premium on web live blogs.

## Evidence by slide

| Slide | Basis |
|---|---|
| 1 | Proposed product and fictional example. Cover artwork illustrates a fictional player. |
| 2 | Media.net, Google and sports-trigger references above. Human image illustrates an operator. |
| 3 | [Topic fixtures and campaign catalogue](../contextsync/topics.py) and [eligibility tests](../tests/test_topics.py). |
| 4 | [Architecture](integration.md), [shared evaluator](../contextsync/engine.py) and [structured trace](../examples/current.json). |
| 5 | The two reader views come from the running Streamlit app. [Event fixtures](../contextsync/replay.py) identify each page and event. |
| 6 | [64 decision records](../examples/replay.csv) and [commercial assumptions](business-case.md). All prices and outcomes are simulated. |
| 7 | [Proposed experiment and decision rules](business-case.md). No live pilot has occurred. |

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
