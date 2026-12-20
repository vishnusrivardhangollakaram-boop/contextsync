"""Streamlit controls for the two sides of the simulated marketplace."""

import base64
import json
from dataclasses import asdict
from html import escape
from pathlib import Path

import streamlit as st

from .engine import Choice
from .serving import BASE, CHANGES, DEFAULT_AD, Line, deliver, ingest
from .topics import INTENTS, SAMPLES, VOCABULARY
from .views import WHY, audit_table

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = ("No section", *VOCABULARY)
PICTURES = {"Mobile": "left top", "Cooking": "right top", "Travel": "left bottom"}
MODELS = {"Phone review": "Mobile", "Apple pie": "Cooking", "Travel": "Travel"}
COLORS = {
    "Mobile": "#164576",
    "Kitchen": "#823b20",
    "Travel": "#00594d",
    "Fitness": "#55357d",
    "Advertiser": "#075578",
    "Cricket": "#075343",
    "Century": "#193c72",
    "Stationery": "#503070",
}


@st.cache_data
def contact_sheet():
    return base64.b64encode((ROOT / "assets/editorial.jpg").read_bytes()).decode(
        "ascii"
    )


def html(body):
    st.html('<div class="cs">' + body + "</div>")


def banner(k, h):
    html(
        f'<div class="k">{k}</div><div class="main-h" role="heading" aria-level="1">{h}</div>'
    )


def active_line():
    return st.session_state.get("line")


def set_campaign():
    s = st.session_state
    try:
        ad = Line(
            Choice.CUSTOM,
            s.brand.strip(),
            s.copy_text.strip(),
            tuple(s.topics),
            int(s.cpm),
            tuple(s.intents),
            tuple(s.avoid),
            tuple(x.strip() for x in s.phrases.split(",") if x.strip()),
            s.strong,
        )
    except ValueError as exc:
        s.feedback = str(exc)
        return
    s.line = ad
    s.feedback = ""
    targets = {
        "Travel": "Travel",
        "Cooking": "Apple pie",
        "Mobile": "Phone review",
        "Fitness": "Fitness",
        "Cricket": "Cricket",
    }
    s.sample = targets[ad.topics[0]]
    for key in list(s):
        if key.startswith(("headline_", "excerpt_", "switch_")) or key in (
            "policy",
            "floor",
            "cms",
            "replacement",
        ):
            del s[key]


def disable_campaign():
    st.session_state.pop("line", None)
    st.session_state.pop("feedback", None)


def campaign_editor():
    banner("Advertiser  /  One test campaign", "Choose where your ad can compete")
    st.write(
        "Try the prefilled travel campaign. Save it, then return to Ad preview to see it compete with Lakehouse on the Udaipur story."
    )
    ad = DEFAULT_AD
    left, right = st.columns([1.12, 1], gap="large")
    with left:
        with st.form("setup", enter_to_submit=False):
            a, b = st.columns([2, 1])
            a.text_input("Sponsor", ad.brand, key="brand", max_chars=30)
            b.number_input("Bid (₹ CPM)", 1, 1000, ad.cpm, key="cpm")
            st.text_input("Approved ad copy", ad.copy, key="copy_text", max_chars=85)
            a, b = st.columns(2)
            a.multiselect(
                "Allowed topics", list(VOCABULARY), default=ad.topics, key="topics"
            )
            b.multiselect(
                "Allowed intent",
                INTENTS,
                default=ad.intents,
                key="intents",
                placeholder="Any intent",
            )
            st.multiselect(
                "Avoid these contexts",
                ["Recall", "Disruption", "Politics"],
                default=ad.risks,
                key="avoid",
            )
            st.text_input(
                "Phrases to exclude",
                key="phrases",
                placeholder="budget hotel, renovation",
                max_chars=160,
            )
            st.checkbox("Require strong topic evidence", key="strong")
            st.form_submit_button(
                "Save test campaign",
                type="primary",
                on_click=set_campaign,
                width="stretch",
            )
        if st.session_state.get("feedback"):
            st.error(st.session_state.feedback)
        st.caption(
            "This session holds one custom campaign. Saving updates it and resets the preview to the first selected topic. No ad is published."
        )
    with right:
        live = active_line()
        if live:
            st.success(
                "Active in this session. Open Ad preview to inspect the auction."
            )
            html(
                f"""<div class="ad Advertiser"><div class="k">Ad / {escape(live.brand)} · ₹{live.cpm} CPM</div><b>{escape(live.copy)}</b></div>"""
            )
            st.write(
                "Targets",
                ", ".join(live.topics),
                " · ",
                ", ".join(live.intents) or "All intents",
            )
            st.button("Remove test campaign", on_click=disable_campaign)
        else:
            st.info("No custom bid yet. The six sample campaigns are active.")
        st.markdown("**Competing campaigns**")
        html(
            audit_table(
                [
                    {
                        "Name": c.brand,
                        "Topic": ", ".join(c.topics) or "Broad",
                        "Bid": f"₹{c.cpm}",
                    }
                    for c in BASE
                ]
            )
        )
        st.caption(
            "A bid is the net price per 1,000 impressions (CPM). Editorial holds and emergency rules always take precedence. Use fictional, pre-approved copy without factual claims."
        )
        st.caption(
            "Try a ₹135 bid, then ₹185. A higher bid helps only on eligible pages. Add “lake hotels” as an exclusion to remove the Udaipur placement."
        )


def show_paper(decision):
    r = decision.rendered
    sig = r.signals
    a = decision.after
    winner = a.best
    creative = a.line
    label = escape(creative.brand) if creative else "House message"
    copy = escape(creative.copy) if creative else "Continue reading."
    price = f"Winning bid of ₹{winner.cpm} CPM" if creative else "No paid ad"
    bg = COLORS.get(winner.creative.value, "#384b60")
    heading = escape(r.title or "Untitled article")
    excerpt = escape(r.excerpt[:185]) + ("…" if len(r.excerpt) > 185 else "")
    image = ""
    visual = PICTURES.get(sig.topic)
    if (
        visual
        and not sig.risks
        and (r.title, r.excerpt) in [SAMPLES[k] for k in MODELS]
    ):
        image = f"""<div class="press-img" style="background-image:url(data:image/jpeg;base64,{contact_sheet()});background-position:{visual}"></div>"""
    card = f"""<article class="paper">
    <div class="between pressbar"><span>Dayline</span><small>Publisher preview &nbsp; / &nbsp; {escape(r.version)}</small></div>
    <div class="inside">
        <div class="story">{image}<div><div class="article">{heading}</div><div class="copy">{excerpt}</div></div></div>
        <div class="ad creative" style="background:{bg}"><div class="k">{"AD / " if creative else ""}{label}</div><b>{copy}</b></div>
        <div class="between reportline"><strong>{price}</strong><span>{sum(x.eligible for x in a.bids)} of {len(a.bids)} bids eligible</span></div>
    </div></article>"""
    html(card)
    if not creative:
        st.warning(
            {
                "UNVERIFIED_PAGE": "No paid ad because the content or permission is missing.",
                "EDITORIAL_HOLD": "An editorial or emergency hold blocks every commercial campaign.",
            }.get(
                winner.reason,
                "No eligible bid clears the floor or the suitability rules.",
            )
        )
    elif winner.creative == Choice.PAPER:
        st.caption(
            "Paper Club has separate broad approval. No higher eligible topic bid remained."
        )
    elif winner.creative == Choice.CENTURY:
        st.caption(
            "Approved page and scorer agree on E42. Change the scorer before display to see the fallback."
        )
    if a.gate not in ("TOPIC_ONLY", "MATCH"):
        st.caption(WHY.get(a.gate, a.gate))


def explain(decision):
    rev = decision.rendered
    sig = rev.signals
    terms = sorted(set(sig.matched.get(sig.topic, [])))
    evidence = ", ".join(terms[:7]) or (
        "Trusted section" if sig.topic != "Unclear" else "No safe topic match"
    )
    risk = ", ".join(sig.risks)
    html(f"""<div class="explain"><div class="between"><strong>{sig.topic} &nbsp; / &nbsp; {sig.intent}</strong><span>{sig.strength} evidence</span></div>
    <div class="fine">{escape(rev.basis)} · {escape(evidence)}</div>{'<div class="flag">Flagged · ' + escape(risk) + "</div>" if risk else ""}</div>""")
    if sig.topic == "Unclear" and not sig.risks:
        st.caption(
            "No reliable agreement. Only independently approved broad demand can compete."
        )
    if decision.change != "Unchanged":
        if decision.before.best.cpm:
            prev = decision.before
            after = decision.after
            st.info(
                f"Before display · {decision.change}. {prev.line.brand} at ₹{prev.best.cpm} → {after.line.brand if after.line else 'House message'} at ₹{after.best.cpm} CPM. Only the final placement can count."
            )
        else:
            st.caption("No paid winner to recheck. This opportunity ends here.")


def preview(campaign):
    banner("Publisher  /  Contextual targeting", "Which ad fits this page?")
    st.caption(
        "Change the story or edit the text. Watch the server filter campaigns before comparing bids. All prices and placements are simulated."
    )
    if active_line():
        st.success(
            "Test campaign active · "
            + active_line().brand
            + " · ₹"
            + str(active_line().cpm)
            + " CPM"
        )
    st.session_state.setdefault("sample", "Phone review")
    example = (
        st.pills(
            "Article examples",
            list(SAMPLES),
            key="sample",
            label_visibility="collapsed",
        )
        or "Phone review"
    )
    title, body = SAMPLES[example]
    left, right = st.columns([1, 1.18], gap="large")
    with left:
        title = st.text_input(
            "Article headline", title, key="headline_" + example, max_chars=165
        )
        body = st.text_area(
            "Adjacent text", body, key="excerpt_" + example, height=90, max_chars=1000
        )
        a, b, c = st.columns([1.3, 1.22, 1])
        state = a.selectbox(
            "Publisher policy", ["Approved", "Unknown", "Editorial hold"], key="policy"
        )
        section = b.selectbox("CMS section", SECTIONS, key="cms")
        floor = c.number_input(
            "Floor (₹ CPM)", min_value=0, max_value=1000, value=0, key="floor"
        )
        rev = ingest(
            title,
            body,
            story="article-" + str(list(SAMPLES).index(example) + 1),
            version="r42"
            if example == "Live score" and (title, body) == SAMPLES[example]
            else "r1",
            fixture=example == "Live score",
            approved=state == "Approved",
            hold=state == "Editorial hold",
            section=None if section == SECTIONS[0] else section,
        )
        change = st.selectbox(
            "Before display",
            CHANGES if rev.live else CHANGES[:-1],
            key="switch_" + example + str(bool(rev.live)),
        )
        replacement = None
        if change == "Article replaced":
            new = st.selectbox(
                "New story in the same slot",
                list(SAMPLES),
                index=1 if example != "Apple pie" else 0,
                key="replacement",
            )
            replacement = SAMPLES[new]
        d = deliver(
            rev,
            extra=active_line(),
            change=change,
            replacement=replacement,
            floor=floor,
            campaign=campaign,
        )
        explain(d)
    with right:
        show_paper(d)
    st.caption(
        "Use fictional text only. Inputs go to this Streamlit session. The publisher’s content management system (CMS) supplies the optional section in production."
    )
    a, b = st.columns([1.1, 1], gap="large")
    with a:
        st.markdown("**Auction decisions**")
        html(audit_table(d.after.table()))
        st.caption(
            "Highest eligible CPM wins in this simulation. An existing server would retain deal priority, budgets and pacing."
        )
    with b:
        st.markdown("**How the server decided**")
        r = d.rendered
        sig = r.signals
        html(f"""<div class="trace">
        <div><strong>1 &nbsp; Resolve</strong> {r.story} / {r.version} / summary-1</div>
        <div><strong>2 &nbsp; Classify</strong> {sig.topic} · {sig.intent} · {sig.strength}</div>
        <div><strong>3 &nbsp; Filter</strong> {sum(not x.eligible for x in d.after.bids)} campaigns excluded before price ranking</div>
        <div><strong>4 &nbsp; Display</strong> {escape(d.after.line.brand) if d.after.line else "House message"} · {int(bool(d.after.best.cpm))} paid render</div>
        </div>""")
        with st.expander("Topic scores and evidence"):
            st.table(
                [
                    {
                        "Topic": k,
                        "Points": sig.scores[k],
                        "Matched words": ", ".join(sig.matched[k]) or "—",
                    }
                    for k in sig.scores
                ]
            )
            st.write("Matched phrases", ", ".join(sig.phrases) or "None")
            st.caption(
                "Distinct terms count twice in a headline or once in the excerpt. A specific phrase adds three points. One anchor bonus per topic. Require three points, a two-point lead and corroboration. Strength is a rule label, not a probability."
            )
            st.caption(
                "Different confident text and section labels suppress targeted bids. Sparse text can use an approved section if no risk is flagged. The live example also checks independent structured evidence."
            )
        with st.expander("Inspect the decision record"):
            st.json(d.record())
            if active_line():
                st.json(asdict(active_line()))
        st.download_button(
            "Download decision JSON",
            json.dumps(d.record(), ensure_ascii=False, indent=2),
            "contextsync-decision.json",
            "application/json",
        )


def guide():
    with st.expander("90-second walkthrough  ·  Start here"):
        st.markdown("""
**0–20s · Ad preview**  \nCompare Phone review and Apple pie. Try Pancakes, then Recall. One uses the surrounding words to choose cookware. The other stops all paid ads.

**20–45s · Campaign builder**  \nSave Wayfarer with its sample settings and return to Ad preview. On Travel, ₹185 wins. Raise the floor to ₹200 or select a different CMS section. See the rejected bids below the article.

**45–65s · Ad preview**  \nReset the floor and section. Select Live score and choose Scorer withdraws before display. The ₹180 ad loses eligibility. The ₹105 cricket ad can still compete.

**65–90s · Evidence and Pilot economics**  \nInspect the missed headlines, then vary the number of lost impressions. A more relevant ad can still reduce net yield.
""")
