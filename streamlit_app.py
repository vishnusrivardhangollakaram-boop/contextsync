"""Interactive, offline simulation. No real match feed or commercial ad calls."""

import base64
import csv
from dataclasses import asdict
from decimal import Decimal
from io import StringIO
from pathlib import Path

import streamlit as st

from contextsync.economics import Inventory, Mix
from contextsync.engine import Campaign, Rule, evaluate, trace
from contextsync.replay import EDITIONS, MOMENTS, context, replay, sandbox, summary
from contextsync.topics import CATALOG, SAMPLES, target
from contextsync.views import WHY, audit_table, reader_html

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/vishnusrivardhangollakaram-boop/contextsync"
LABELS = [m.label for m in MOMENTS]
st.set_page_config(
    page_title="ContextSync | Contextual targeting", page_icon="🏏", layout="wide"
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


def currency(x):
    return f"₹{x:,.2f}"


def file_csv(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def campaign_controls():
    with st.expander("Live cricket campaign settings", expanded=False):
        st.caption(
            "The replay, policy comparison and request builder share these settings. Inventory and Economics have independent assumptions."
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
        on_click=values,
        kwargs={"moment": LABELS[(index + 1) % len(LABELS)]},
        width="stretch",
    )
    reset.button(
        "Reset",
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


def page_demo():
    heading("Contextual targeting / Publisher preview", "Which ad fits this page?")
    st.write(
        "Switch between Apple phone and Apple pie, or edit the article. The server checks the topic before comparing prices."
    )
    example = (
        st.pills(
            "Sample article",
            list(SAMPLES),
            default="Apple phone",
            key="sample",
            label_visibility="collapsed",
        )
        or "Apple phone"
    )
    title, body = SAMPLES[example]
    left, right = st.columns([1, 1.05], gap="large")
    with left:
        title = st.text_input(
            "Article headline", value=title, key="title_" + example, max_chars=180
        )
        body = st.text_area(
            "Adjacent text",
            value=body,
            key="body_" + example,
            height=100,
            max_chars=1200,
        )
        st.caption(
            "Use sample text only. The demo sends your input to Streamlit for processing. It does not fetch URLs or call external classification services."
        )
        a, b = st.columns([1.4, 1])
        state = a.selectbox(
            "Publisher policy",
            ["Approved", "Unknown", "Editorial hold"],
            key="approval",
        )
        floor = b.number_input(
            "CPM floor (₹)", min_value=0, max_value=500, value=0, key="floor"
        )
        signals, bids, winner = target(
            title,
            body,
            approved=state == "Approved",
            hold=state == "Editorial hold",
            floor=floor,
        )
        words = ", ".join(signals.matched.get(signals.topic, []))
        evidence = words or "No topic clears the evidence threshold."
        html(
            f'<div class="explain"><div class="k">Topic / {signals.topic}</div>{evidence}</div>'
        )
    with right:
        chosen = next((c for c in CATALOG if c.creative == winner.creative), None)
        line = f"Ad / {chosen.line}" if chosen else "Publisher message"
        copy = chosen.copy if chosen else "Continue reading."
        why = {
            "EDITORIAL_HOLD": "Commercial ads paused by policy.",
            "UNVERIFIED_PAGE": "Missing content or page approval.",
            "NO_DEMAND": "No eligible bid clears the floor.",
        }
        verdict = why.get(winner.reason, f"Winning bid of ₹{winner.cpm} CPM")
        html(f"""<div class="ad {winner.creative.value} articlead"><div class="k">{line}</div><b>{copy}</b></div>
        <div class="reason">{verdict}</div>""")
        labels = {
            "WRONG_TOPIC": "Other topic",
            "EDITORIAL_HOLD": "On hold",
            "UNVERIFIED_PAGE": "No approval",
            "BELOW_FLOOR": "Below floor",
            "ELIGIBLE": "Outbid",
        }
        rows = [
            {
                "Campaign": c.line,
                "CPM": f"₹{bid.cpm}",
                "Decision": "Won" if bid == winner else labels[bid.reason],
            }
            for c, bid in zip(CATALOG, bids, strict=True)
        ]
        html(audit_table(rows))
        if signals.topic == "Cricket" and winner.cpm:
            st.caption(
                "Text alone can qualify a general cricket ad. Open Match replay to test a claim about a particular score."
            )
        elif signals.restricted:
            st.caption(
                "A sensitive term pauses commercial ads even when the publisher selects Approved."
            )
        else:
            st.caption(
                "Only Paper Club has broad approval. All commercial ads require an approved page and must meet the price floor."
            )
    with st.expander("Inspect the targeting rule and auction record"):
        st.write(
            "Each distinct supported term counts twice in the headline or once in the excerpt. A topic needs two terms, a score of at least three and a lead of at least two. Repetition does not add weight. Apple alone carries no score."
        )
        st.write(
            "The topic rules and small sensitive-word list illustrate the mechanism in English. Production requires a validated taxonomy and publisher safety controls."
        )
        st.json(
            {
                "classification": asdict(signals),
                "approval": state,
                "floor": floor,
                "candidates": [asdict(bid) for bid in bids],
                "winner": asdict(winner),
            }
        )


def inventory():
    heading(
        "Planning estimate / No ad refresh", "Can the match supply enough impressions?"
    )
    st.write(
        "Plan a 180-minute live blog with 1,000 requests. One sponsor can buy several distinct milestones. Each moment needs its own approved claim and an independent trigger."
    )
    x, y, z = st.columns(3)
    windows = x.slider("Non-overlapping moments", 0, 10, 1, key="window_count")
    length = y.slider("Seconds per moment", 30, 240, 120, 30, key="seconds")
    factor = z.slider(
        "Traffic inside each window (×)", 0.5, 8.0, 1.0, 0.5, key="factor"
    )
    x, y = st.columns(2)
    match = x.slider(
        "Pages aligned with a fresh feed (%)", 0, 100, 80, 5, key="alignment"
    )
    paid = y.slider("Aligned opportunities won and paid (%)", 0, 100, 75, 5, key="paid")
    plan = Inventory(windows, length, 180, Decimal(str(factor)), match, paid)
    values = [
        ("Total requests", "1,000"),
        ("Inside windows", f"{plan.inside:.1f}"),
        ("Aligned", f"{plan.aligned:.1f}"),
        ("Paid premium ads", f"{plan.wins:.1f}"),
    ]
    html(
        '<div class="steps">'
        + "".join(
            f'<div class="step"><span class="meta">{label}</span><b>{value}</b></div>'
            for label, value in values
        )
        + "</div>"
    )
    difference = plan.expected_change(Mix())
    message = f"At the case prices, estimated net change is {'+' if difference >= 0 else '−'}₹{abs(difference):.2f} per 1,000 opportunities."
    if difference > 0:
        st.success(message)
    else:
        st.warning(message)
    st.caption(
        "The base terms are ₹180 premium, ₹105 general, 20 stationery ads at ₹90, full fill and ₹2 extra cost per 1,000. These settings stay fixed on this tab. Change the number of moments from one to five to test a package."
    )
    with st.expander("How the estimate works"):
        st.write(
            "Weight seconds inside the approved windows by their relative request rate. Divide by total weighted seconds. Multiply the resulting share by 1,000, the alignment rate and the paid win rate."
        )
        st.write(
            "The calculation uses fractional expectations before rounding. Thirty-one whole premium placements beat the control. Never add page refreshes to increase the count."
        )
        st.write(
            "The single-match simulator implements one century rule. A multi-moment contract is a commercial scenario. Validate the number and duration of qualifying events from publisher logs."
        )


def economics():
    heading("Illustrative model / 1,000 opportunities", "When does verification pay?")
    st.write(
        "The control sells 1,000 general ads at ₹105 CPM. Vary the proposed mix below. These assumptions are independent of the match replay."
    )
    a, b = st.columns(2, gap="large")
    with a:
        with st.container(horizontal=True):
            for label, number, miss in [
                ("Base case", 100, 0),
                ("Weak demand", 20, 0),
                ("Fill loss", 100, 50),
            ]:
                st.button(
                    label,
                    on_click=values,
                    kwargs={
                        "wins": number,
                        "cheap": 20,
                        "miss": miss,
                        "premium": 180,
                        "cost": 2.0,
                    },
                )
        n = st.slider("Century impressions", 0, 500, 100, key="wins")
        price = st.slider("Century CPM (₹)", 90, 300, 180, 5, key="premium")
        f = st.slider("Stationery impressions at ₹90 CPM", 0, 200, 20, key="cheap")
        empty = st.slider("Unfilled opportunities", 0, 200, 0, key="miss")
        cost = st.slider(
            "Extra cost per 1,000 opportunities (₹)", 0.0, 15.0, 2.0, 0.5, key="cost"
        )
    model = Mix(n, price, f, empty, Decimal(str(cost)))

    def row(title, amount):
        return f'<div class="between"><div>{title}</div><b>{amount}</b></div>'

    target = (
        f"At least {model.needed} premium wins beat the control."
        if model.needed
        else "No feasible allocation beats the control at this price."
    )
    change = model.change
    display = ("+" if change >= 0 else "−") + currency(abs(change))
    with b:
        html(f"""<div class="result"><div class="k">Publisher net change per 1,000</div>
        <div class="big {"loss" if change < 0 else ""}">{display}</div>
        {change * 100 / 105:+.2f}% against the ₹105 control
        {row(f"{n} century ads", currency(n * price / 1000))}
        {row(f"{model.general} general ads", currency(model.general * 105 / 1000))}
        {row(f"{f} stationery ads", currency(f * 90 / 1000))}
        {row(f"{empty} unfilled", currency(0))}
        {row("Extra cost", "−" + currency(model.cost))}
        {row("Net publisher revenue", currency(model.net))}
        <div class="summary">{target} Count unfilled slots and timeouts in the denominator.</div></div>""")
    st.caption(
        "The model uses realized placements, with each paid CPM net of the platform fee. Separately verify platform contribution after incremental serving costs and the buyer’s cost per qualified action."
    )


st.html(ROOT / "assets/style.css")
html(f"""<div class="nav"><div class="brand">Context<i>Sync</i></div>
<div class="site-links"><a href="{REPO}/tree/main/docs" target="_blank" rel="noopener">Documentation</a>
<a href="{REPO}" target="_blank" rel="noopener">GitHub</a></div></div>""")
dashboard = st.container()
ad = campaign_controls()
for tab, render in zip(
    dashboard.tabs(
        [
            "Page targeting",
            "Match replay",
            "Compare rules",
            "Build a request",
            "Inventory",
            "Economics",
        ]
    ),
    [
        page_demo,
        lambda: live(ad),
        lambda: comparison(ad),
        lambda: builder(ad),
        inventory,
        economics,
    ],
    strict=True,
):
    with tab:
        render()
st.divider()
st.caption(
    "Independent product case. MatchDesk, Asha and the sponsors are fictional. The simulator uses synthetic data and makes no live ad requests."
)
