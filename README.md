# ContextSync

**Which ads fit this page, and does the winning message still fit when it appears?**

ContextSync adds a contextual eligibility check to a simulated display ad server. It extracts topic signals from an article, applies publisher and campaign constraints, then passes eligible ads to the existing allocation step. For time-sensitive claims it also checks the exact block the page displays against an independent source. A cricket live blog demonstrates corrections, delays and conflicting versions.

[Live Streamlit demo](https://contextsync-cricket.streamlit.app/) · [Seven-page case PDF](docs/ContextSync.pdf) · [Product documentation](docs/README.md) · [Sample decision](examples/current.json) · [Replay data](examples/replay.csv)

## Try the two-minute demo

1. In **Page targeting**, change Apple phone to Apple pie. A ₹165 phone campaign loses eligibility and the ₹140 cookware ad wins. Try Ambiguous, Sensitive or your own sample text. Raise the price floor to remove bids.
2. In **Match replay**, keep **Split view**. Reader A sees 99 and gets a general cricket ad. Reader B sees 100 and gets the century ad. Switch to **Feed only** to reveal the spoiler.
3. Restore **ContextSync**. Choose **Correction**, **Late replay**, then **New century**. Both tabs now say 100. One still refers to the withdrawn event E42. Only E57 can qualify.
4. In **Compare rules**, compare 16 identical opportunities across four policies. Download the 64-row CSV for an independent audit.
5. In **Build a request**, set the scorer to E42 confirmed. Switch the final check from Unchanged to Scorer retracts and then New hold. Inspect the reason for each outcome.
6. In **Inventory**, compare one 120-second window with five. Under the illustrative base terms, one century loses ₹1.80 per 1,000 opportunities. Five approved windows would earn an additional ₹0.20.
7. In **Economics**, switch from Base case to Weak demand and Fill loss. See how a price premium can still lose money.

## Run locally

Use Python 3.12. No keys or external data providers are required.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. For Streamlit Community Cloud, select branch `main`, entry point `streamlit_app.py` and Python 3.12.

## Verify the results

```bash
python -m unittest discover -s tests -v
python -m examples.export
git diff --exit-code -- examples/
```

The tests exercise ordering, revocations, matching, fallback decisions, final checks, break-even boundaries and Streamlit interactions. One invariant test enumerates 7,680 combinations. Regenerating the examples with the default settings should leave the tree unchanged.

| Policy | Century wins | Known conflicts | Unverified wins | Paid | Gross INR |
|---|---:|---:|---:|---:|---:|
| Category | 0 | 0 | 0 | 14 | 1.470 |
| Page tag | 9 | 3 | 2 | 14 | 2.145 |
| Feed only | 6 | 2 | 0 | 14 | 1.920 |
| ContextSync | 4 | 0 | 0 | 14 | 1.770 |

Each row covers the same 16 synthetic requests. Gross is the sum of winning net CPMs divided by 1,000, before incremental costs. Three decimals preserve the exact aggregate. The mix overrepresents exceptions and cannot predict production performance.

## Repository guide

| Location | Purpose |
|---|---|
| [streamlit_app.py](streamlit_app.py) | UI, controls, CSV export and decision inspector |
| [contextsync/topics.py](contextsync/topics.py) | Excerpt scoring, topic eligibility, price floor and ordinary campaigns |
| [contextsync/engine.py](contextsync/engine.py) | Immutable feed ledger, eligibility, allocation and display checks |
| [contextsync/replay.py](contextsync/replay.py) | Fixture sequence, policy comparison and custom request builder |
| [contextsync/economics.py](contextsync/economics.py) | Exact publisher economics and strict break-even calculation |
| [contextsync/views.py](contextsync/views.py) | Ad copy and plain-language decision explanations |
| [tests](tests/) | Unit, invariant and Streamlit interaction tests |
| [examples](examples/) | Machine-readable inputs and outputs |
| [docs](docs/) | Product decision, integration and evaluation |

## Scope

This is an independent APM case study. It uses a fictional publisher, player, match and advertisers. The cover and sponsor artwork are illustrations. The simulator makes no production bids, tracks no readers and calls no scoring API. Use sample text only. Streamlit processes submitted excerpts on the server. The app does not persist them or send them to a model. It does not represent Media.net’s internal architecture. All prices, operational thresholds and experimental outcomes are hypothetical.
