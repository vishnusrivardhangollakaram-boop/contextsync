# ContextSync

**Which ads should be allowed to bid on this page?** ContextSync adds a relevance check before an existing ad server allocates a display slot. A final check catches changes to the story, publisher permissions or time-sensitive facts before display.

[Open the Streamlit app](https://contextsync.streamlit.app/) · [Seven-slide case](docs/ContextSync.pdf) · [Product and engineering documentation](docs/README.md)

The demo connects an advertiser’s test campaign to an editable publisher page. It explains each rejected bid and exports the display decision. It covers mobile devices, cooking, travel, fitness and cricket.

[![Ad preview with the editable publisher article, matching evidence and winning placement.](docs/images/preview.jpg)](https://contextsync.streamlit.app/)

## Try it in 90 seconds

| Time | Where | What to try |
|---|---|---|
| 0–20 s | Ad preview | Switch from **Phone review** to **Apple pie**. The ₹165 mobile bid loses eligibility. **Pancakes** tests ambiguous language. **Recall** stops paid ads. |
| 20–45 s | Campaign builder | Save **Wayfarer**. Return to Ad preview. The Udaipur story earns a ₹185 bid over Lakehouse at ₹155. Set a ₹200 floor to block both. |
| 45–65 s | Ad preview | Reset the floor to zero and choose **Live score**. Under **Before display**, choose **Scorer withdraws**. A ₹105 general ad replaces the ₹180 claim. |
| 65–90 s | Evidence and Pilot economics | Inspect missed headlines. Increase lost fills from 15 to 25 and check the sign of the modeled net gain. |

## Decision

Start with one publisher, a single display placement and two existing commercial categories. Reuse trusted publisher metadata, allow a text-based fallback and preserve existing commercial rules. Test an independent live-event check only for copy that makes a short-lived claim.

* **Observed in a small test.** On 18 public titles the same rules identify 8 of 15 supported examples from the title alone and 13 with search-excerpt signals. Three outside the supported categories receive no label. The excerpt is a proxy for slot text. [Review every input and result](examples/headlines.csv).
* **Modeled.** Upgrading 80 bids and losing 15 paid impressions at the example prices adds ₹0.65 per 1,000 opportunities after costs. Losing 25 flips the change to −₹0.25. Even the positive case breaches the proposed fill guardrail. [See the arithmetic](docs/business-case.md).
* **Unproven.** Actual lift, buyer demand, label quality across publishers and latency require a controlled pilot. A publisher’s own exact-event rule matches all 16 live replay outcomes under default settings.

## Run locally

Use Python 3.12 or newer. The local suite was run on Python 3.12. No API keys, feed credentials or model downloads are needed.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

On Windows PowerShell use `.venv\Scripts\Activate.ps1`. The cloud entry point is `streamlit_app.py` on branch `main`.

## Reproduce the evidence

```bash
python -m unittest discover -s tests -v
python -m evaluation.report
python -m examples.export
git diff --exit-code -- examples/
```

The tests include 3,936 publisher combinations and 7,680 live-event combinations. The exported [travel auction](examples/travel.json), [recall](examples/recall.json), [revision change](examples/revision.json) and [withdrawal](examples/live_withdrawal.json) are deterministic examples. The separate [64-row replay](examples/replay.csv) compares four live policies.

## Repository map

| Location | Responsibility |
|---|---|
| [topics.py](contextsync/topics.py) | Phrase and term matching, intent, risk flags and abstention |
| [serving.py](contextsync/serving.py) | Revision ingest, campaign filters, allocation and final check |
| [engine.py](contextsync/engine.py) | Shared publisher checks, allocator and live-event verification |
| [studio.py](contextsync/studio.py) and [insights.py](contextsync/insights.py) | Advertiser and publisher views, pilot planner and evidence |
| [evaluation](evaluation/) | Frozen earlier classifier, sourced test titles and local policy comparison |
| [tests](tests/) | Unit, boundary, workflow and regression tests |
| [docs](docs/) | Product requirements, decision rules, contracts, measurement and research |

## Boundaries

This is an independent simulation. Campaigns, people, article examples, prices and match events are fictional. The headline test links to its public sources. Illustrative photographs are generated. Demo inputs are processed in the Streamlit session. Use sample content only. The app sends no real bid requests, reads no viewer profile and charges no advertiser.
