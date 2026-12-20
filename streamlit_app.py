"""Interactive, offline simulation. No real match feed or commercial ad calls."""

import base64
import csv
from io import StringIO
from pathlib import Path

import streamlit as st

from contextsync.engine import Campaign, Rule, evaluate, trace
from contextsync.insights import economics, evidence
from contextsync.replay import EDITIONS, MOMENTS, context, replay, sandbox, summary
from contextsync.studio import campaign_editor, guide, preview
from contextsync.views import WHY, audit_table, reader_html

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/vishnusrivardhangollakaram-boop/contextsync"
LABELS = [m.label for m in MOMENTS]
st.set_page_config(
    page_title="ContextSync | Contextual targeting",
    page_icon=":material/filter_center_focus:",
    layout="wide",
)


@st.cache_data
def artwork():
    return base64.b64encode((ROOT / "assets/asha.jpg").read_bytes()).decode("ascii")


def html(s):
    st.html('<div class="cs">' + s + "</div>")


def heading(topic, title):
    html(
        f'<div class="k">{topic}</div><div class="main-h" role="heading" aria-level="1">{title}</div>'
    )


def values(**settings):
    st.session_state.update(settings)


def file_csv(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def campaign_controls():
    with st.expander("Live campaign settings", expanded=False):
        st.caption(
            "The replay, request builder and verified Live score example share these settings. The live inventory estimate uses the same bid and time window."
        )
        a, b, c = st.columns(3)
        price = a.slider("Century CPM (₹)", 60, 300, 180, 5, key="bid")
        freshness = b.slider(
            "Maximum heartbeat age (seconds)", 5, 60, 15, 5, key="fresh"
        )
        window = c.slider(
            "Celebration window (seconds)", 10, 300, 120, 10, key="window"
        )
        allow = st.toggle(
            "Allow the ₹105 general cricket ad when the century is ineligible",
            True,
            key="fallback",
        )
        st.caption(
            "CPM is the net price per 1,000 paid impressions. An independent stationery buyer bids ₹90 CPM. Each sponsor nominates a single ad."
        )
    return Campaign(price, allow, freshness, window)


def live(ad):
    heading("Simulated live blog / Match M17", "Can the ad celebrate yet?")
    moment = st.pills(
        "Match state",
        LABELS,
        default=LABELS[1],
        key="moment",
        label_visibility="collapsed",
    )
    index = LABELS.index(moment or LABELS[1])
    m = MOMENTS[index]
    frame = context(index, 0)
    active = frame.ledger.current.event if frame.ledger.current else "No century"
    html(f"""<div class="feed"><div><b>{m.heading}.</b> {m.detail}</div>
    <div class="meta">Feed {active} / {m.heartbeat_s}s since heartbeat</div></div>""")
    selector, advance, reset = st.columns([5, 1, 1], vertical_alignment="center")
    rule = Rule(
        selector.segmented_control(
            "Auction rule",
            [r.value for r in Rule],
            default=Rule.BOTH.value,
            key="rule",
            label_visibility="collapsed",
        )
        or Rule.BOTH.value
    )
    advance.button(
        "Next event",
        key="advance",
        on_click=values,
        kwargs={"moment": LABELS[(index + 1) % len(LABELS)]},
        width="stretch",
    )
    reset.button(
        "Reset",
        key="reset_live",
        on_click=values,
        kwargs={
            "moment": LABELS[1],
            "rule": Rule.BOTH.value,
            "bid": 180,
            "fresh": 15,
            "window": 120,
            "fallback": True,
        },
        width="stretch",
    )
    for side, col in enumerate(st.columns(2, gap="medium")):
        view = EDITIONS[m.pages[side]]
        ctx = context(index, side)
        d = evaluate(ctx, ad, rule)
        with col:
            html(reader_html("AB"[side], view, d, artwork()))
            with st.expander(f"Inspect reader {'AB'[side]}’s auction"):
                for bid in d.bids:
                    status = (
                        "Won"
                        if bid.creative == d.winner
                        else "Outbid"
                        if bid.eligible
                        else "Excluded"
                    )
                    st.markdown(f"**{bid.creative.value} · ₹{bid.cpm} CPM · {status}**")
                    st.caption(WHY[bid.reason])
                st.json(trace(ctx, ad, rule), expanded=False)
    st.caption(
        "Try Correction, then New century. Watch the event IDs even when both scores say 100. Each state simulates a fresh request, with no automatic ad refresh."
    )


def comparison(ad):
    heading("Offline replay / 8 states × 2 readers", "What does each rule give up?")
    st.write(
        "The same 16 requests run through every rule. The test deliberately includes failures and gives every state equal weight."
    )
    rows = [replay(r, ad) for r in Rule]
    totals = [summary(row) for row in rows]
    html(audit_table(totals))
    feed, sync = totals[-2:]
    diff = sync["Gross"] - feed["Gross"]
    st.info(
        f"ContextSync changes gross revenue by {'+' if diff >= 0 else '−'}₹{abs(diff):.3f} against the feed trigger and prevents {feed['Conflicts'] - sync['Conflicts']} conflicting placements in this replay."
    )
    st.markdown("**How to read the results**")
    st.write(
        "Category uses the topic. Page tag trusts the displayed summary. Feed only trusts the official score. ContextSync checks both and requires the same event ID."
    )
    st.caption(
        "Conflicts disagree with current evidence. Unverified claims lack fresh evidence or exceed the window. Both counts apply only to winning century ads. Gross is the sum of winning CPMs divided by 1,000, before incremental costs."
    )
    flat = [r for result in rows for r in result]
    st.download_button(
        "Download all 64 decisions",
        file_csv(flat),
        "contextsync-replay.csv",
        "text/csv",
    )
    with st.expander("Inspect the request log"):
        st.dataframe(flat, hide_index=True, width="stretch")


def builder(ad):
    heading("Ad operations / Request builder", "Test an unusual combination")
    st.write(
        "Choose the evidence independently. This tests the proposed ContextSync rule with the campaign settings below."
    )
    left, right = st.columns(2, gap="large")
    with left:
        edition = st.selectbox(
            "Displayed summary",
            list(EDITIONS),
            format_func=lambda n: (
                f"r{n} / {EDITIONS[n].runs} runs / {EDITIONS[n].headline}"
            ),
            index=1,
        )
        scorer = st.selectbox(
            "Latest scorer state",
            ["No century", "E42 confirmed", "E42 withdrawn", "E57 confirmed"],
            index=1,
        )
        status = st.selectbox(
            "Page context",
            [
                "Approved",
                "Unknown",
                "Editorial hold",
                "Other topic",
                "Other match",
                "Other player",
            ],
        )
        age = st.slider("Seconds since heartbeat", 0, 90, 2)
        elapsed = st.slider("Seconds since milestone", 0, 360, 10)
        render = st.radio(
            "Before the ad renders",
            ["Unchanged", "Revision changes", "Scorer retracts", "New hold"],
            horizontal=True,
        )
    with right:
        ctx = sandbox(
            edition=edition,
            scorer=scorer,
            age=age,
            elapsed=elapsed,
            status=status,
            render=render,
        )
        d = evaluate(ctx, ad)
        st.metric(
            "Final placement",
            d.winner.value,
            f"₹{d.cpm} CPM" if d.cpm else "No paid impression",
            delta_color="off",
            delta_arrow="off",
        )
        st.write(WHY[d.reason])
        for b in d.bids:
            st.markdown(f"**{b.creative} / ₹{b.cpm} CPM**")
            st.caption(
                WHY[b.reason]
                if not b.eligible
                else "Wins"
                if b.creative == d.winner
                else "Eligible but outbid"
            )
        st.caption(
            "A changed revision models one retry on an approved cricket summary without a claim. A new editorial hold cancels paid demand."
        )
        st.json(trace(ctx, ad, Rule.BOTH), expanded=False)


st.html(ROOT / "assets/style.css")
html(f"""<div class="nav"><div class="brand">Context<i>Sync</i></div>
<div class="site-links"><a href="{REPO}/blob/main/docs/ContextSync.pdf" target="_blank" rel="noopener">Case PDF</a>
<a href="{REPO}/tree/main/docs" target="_blank" rel="noopener">Documentation</a>
<a href="{REPO}" target="_blank" rel="noopener">GitHub</a></div></div>""")
guide()
publisher, editor, events, review, plan = st.tabs(
    ["Ad preview", "Campaign builder", "Live updates", "Evidence", "Pilot economics"]
)
with events:
    container = st.container()
    ad = campaign_controls()
    with container:
        live(ad)
    with st.expander("Compare four rules and download the 64 decisions"):
        comparison(ad)
    with st.expander("Test a custom live request"):
        builder(ad)
with publisher:
    preview(ad)
with editor:
    campaign_editor()
with review:
    evidence()
with plan:
    economics()
st.divider()
st.caption(
    "Independent product case · Fictional pages, campaigns and prices. The Evidence tab identifies separate public test headlines. No real ads are bought or billed."
)
