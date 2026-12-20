"""Reproducible pilot economics and context evaluation panels."""

import csv
import io
from decimal import Decimal

import streamlit as st

from evaluation.report import assess, metrics, reference_check

from .economics import Inventory, Mix
from .pilot import Pilot
from .studio import banner, html
from .views import audit_table


def amount(n):
    return ("+" if n > 0 else "−" if n < 0 else "") + f"₹{abs(n):,.2f}"


def evidence():
    banner("Evidence  /  18 public titles", "What does nearby text add?")
    st.write(
        "The same rules see each headline twice. The second pass adds words and phrases from the search excerpt as a proxy for article context. No publisher section, user data or bid price enters either pass."
    )
    items = assess()
    title = metrics(items)
    combined = metrics(items, "With excerpt")
    cols = st.columns(4)
    for col, label, val in zip(
        cols,
        ["Headline only", "With excerpt", "Still unresolved", "Outside scope declined"],
        [
            f"{title['correct']} / {title['eligible']}",
            f"{combined['correct']} / {combined['eligible']}",
            str(combined["misses"]),
            f"{combined['oos']} / 3",
        ],
        strict=True,
    ):
        col.metric(label, val)
    st.info(
        "Extra context recovered five supported titles. The Italy guide and the Australia–India series report remained unclear. Test publisher labels and safe fallback on those pages."
    )
    st.caption(
        "Small convenience sample with topic-specific searches. Search snippets can reflect the query and differ from real slot text. Reference labels have no independent review. The earlier three-topic baseline is included in the CSV."
    )
    which = st.radio(
        "Show headlines",
        ["Recovered", "Unresolved", "All", "Outside scope"],
        horizontal=True,
    )

    def include(x):
        if which == "Recovered":
            return (
                x["Current"] == "Unclear"
                and x["With excerpt"] == x["Expected"] != "Unclear"
            )
        if which == "Outside scope":
            return x["Expected"] == "Unclear"
        return which == "All" or x["Expected"] != x["With excerpt"]

    view = [
        {
            "Headline": x["Headline"],
            "Title only": x["Current"],
            "With excerpt": x["With excerpt"],
            "Expected": x["Expected"],
            "Source": x["Source"],
        }
        for x in items
        if include(x)
    ]
    st.dataframe(
        view,
        hide_index=True,
        column_config={
            "Source": st.column_config.LinkColumn(display_text="Source"),
            "Headline": st.column_config.TextColumn(width="large"),
        },
        width="stretch",
    )
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=list(items[0]))
    w.writeheader()
    w.writerows(items)
    st.download_button(
        "Download the 18 decisions", f.getvalue(), "headline-review.csv", "text/csv"
    )
    with st.expander("Why compare against a publisher’s own rule?"):
        st.write(
            "The strongest alternative is an exact event key set by the publisher. The table uses the fixed 16-request replay, identical inputs and default prices. Same CPM counts agreements with ContextSync."
        )
        html(audit_table(reference_check()))
        st.write(
            "The local exact-ID rule ties on all 16. Test setup time, cross-template reuse and dispute handling before building a shared service. Keep a reliable local rule if it costs less."
        )
    st.caption(
        "A production evaluation would hold out entire publishers and story revisions, label both topic and suitability independently and report precision, recall, abstention and error costs per segment."
    )


def economics():
    banner(
        "Planning model  /  Illustrative inputs",
        "How much relevance can the publisher afford?",
    )
    st.write(
        "Start with 1,000 paid opportunities at ₹90 CPM. Replace some with eligible higher bids, lose others to no-fill and subtract extra costs. These are assumptions, not measured lift."
    )
    a, b = st.columns([1, 1.05], gap="large")
    with a:
        upgraded = st.slider(
            "Impressions moving to targeted demand", 0, 500, 80, 5, key="upgraded"
        )
        lost = st.slider("Additional unfilled opportunities", 0, 250, 15, 5, key="lost")
        rate = st.slider("Targeted CPM (₹)", 60, 300, 140, 5, key="price")
        cost = st.slider(
            "Extra cost per 1,000 (₹)", 0.0, 15.0, 2.0, 0.5, key="incremental"
        )
        p = Pilot(upgraded, lost, 90, rate, Decimal(str(cost)))
    with b:
        hurdle = (
            f"{p.threshold} targeted wins clear costs at this mix."
            if p.threshold
            else "No feasible mix clears costs at these prices."
        )
        html(f"""<div class="result"><div class="k">Net change per 1,000 opportunities</div>
        <div class="big {"loss" if p.delta < 0 else ""}">{amount(p.delta)}</div>
        <div class="between"><span>Price difference × {p.upgrades} wins</span><strong>{amount(p.gain)}</strong></div>
        <div class="between"><span>{p.lost} lost fills at ₹90 CPM</span><strong>{amount(-p.loss)}</strong></div>
        <div class="between"><span>Incremental cost</span><strong>{amount(-p.cost)}</strong></div>
        <div class="between"><span>Net publisher revenue</span><strong>₹{90 + p.delta:,.2f}</strong></div>
        <div class="summary">{hurdle}</div></div>""")
    st.caption(
        "At the defaults, 80 better bids add ₹4.00. Losing 15 fills costs ₹1.35. After ₹2.00 in extra cost, net gain is ₹0.65. Change lost fills to 25 and the gain disappears."
    )
    if lost > 5:
        st.warning(
            f"Hold expansion. Losing {lost} of 1,000 paid impressions reduces fill by {lost / 10:.1f} percentage points. The proposed limit is 0.5 points, even with positive net yield."
        )
    elif p.delta <= 0:
        st.warning("Hold expansion. The model does not clear incremental costs.")
    else:
        st.info(
            "The modeled fill and yield checks pass. Measure relevance, service latency, buyer results and platform margin in shadow and pilot testing before deciding to scale."
        )
    with st.expander("Live example · Inventory and economics in one calculation"):
        st.write(
            "One 180-minute match, 1,000 requests and no additional refresh. The premium campaign uses the CPM and timing settings from Live updates. Standard cricket demand pays ₹105 CPM."
        )
        form = st.columns(3)
        windows = form[0].slider("Non-overlapping moments", 0, 10, 1, key="moments")
        factor = form[1].slider(
            "Traffic multiplier", 0.5, 8.0, 1.0, 0.5, key="multiplier"
        )
        aligned = form[2].slider("Page agreement (%)", 0, 100, 80, 5)
        a, b, c = st.columns(3)
        won = a.slider("Eligible paid win rate (%)", 0, 100, 75, 5)
        blanks = b.slider("Extra unfilled impressions", 0, 150, 0, 5)
        fee = c.slider("Live costs per 1,000 (₹)", 0.0, 15.0, 2.0, 0.5)
        prem = st.session_state["bid"]
        seconds = st.session_state["window"]
        inv = Inventory(windows, seconds, 180, Decimal(str(factor)), aligned, won)
        mix = Mix(premium=0, rate=prem, paper=20, empty=blanks, cost=Decimal(str(fee)))
        delta = inv.expected_change(mix)
        possible = min(inv.wins, Decimal(980 - blanks))
        x, y, z = st.columns(3)
        x.metric("Expected paid premium ads", f"{possible:.1f}")
        y.metric("Wins needed for a gain", mix.needed if mix.needed else "Infeasible")
        z.metric("Net per 1,000 vs control", amount(delta))
        st.write(
            f"An approved moment lasts {seconds}s at ₹{prem} CPM. The model assigns 20 impressions to an unrelated ₹90 buyer as a stress assumption. Other paid impressions earn ₹105 CPM. It uses unrounded expected wins."
        )
        st.caption(
            "At default prices, one moment loses ₹1.80. Five moments gain just ₹0.20 before additional coordination costs. The calculation assumes all configured moments occur. The replay supplies no traffic forecast."
        )
    st.markdown("**Pilot decision**")
    st.write(
        "Require positive net yield with the confidence interval above zero, positive platform contribution, acceptable buyer acquisition costs and no severe suitability incidents. Monitor fill, response time and reader complaints."
    )
