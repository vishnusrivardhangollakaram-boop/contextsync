"""Presentation helpers. Only controlled fixture values and numeric inputs enter HTML."""

from html import escape

from .engine import Choice, Decision
from .replay import Edition

COPY = {
    Choice.CENTURY: (
        "Ad / Boundary",
        "Asha’s century.<br><span>Celebrate the 100.</span>",
    ),
    Choice.GENERAL: ("Ad / Boundary", "Explore our<br>cricket collection."),
    Choice.PAPER: ("Ad / Paper Club", "Fresh pages.<br>New ideas."),
    Choice.HOUSE: ("Publisher message", "Stay with the live blog."),
}
WHY = {
    "EDITORIAL_HOLD": "The publisher has paused all commercial ads, regardless of bid.",
    "UNVERIFIED_PAGE": "The server cannot verify that this page accepts commercial ads.",
    "CATEGORY_ONLY": "The broad rule admits general cricket demand only.",
    "WRONG_TOPIC": "This page is outside the cricket campaign.",
    "WRONG_MATCH": "This match falls outside the century sponsorship.",
    "STALE_FEED": "The last heartbeat exceeds the freshness limit.",
    "REVOKED": "The scorer withdrew the event on this page. The old ID stays blocked.",
    "NO_CONFIRMATION": "There is no current century for this player and match.",
    "EXPIRED": "The sponsor’s celebration window has closed.",
    "MISSING_DISCLOSURE": "This summary does not show Asha’s century.",
    "DIFFERENT_EVENT": "The reader’s page and the scorer refer to different events.",
    "LATE_RETRACTION": "The scorer withdrew the claim before display. Cancel and retry once.",
    "REVISION_CHANGED": "The page changed before display. Cancel the ad and retry once.",
    "OUTBID": "The independent campaign outbids the sponsor’s nominated ad.",
    "VARIANT_SELECTED": "Only one message from this sponsor may compete.",
    "FALLBACK_OFF": "The sponsor has disabled general cricket ads.",
    "CONFLICT": "The ad claims a milestone that the page and scorer disagree on.",
    "UNVERIFIED": "The rule admits this ad without current evidence.",
    "MATCH": "The displayed page and scorer agree on the century.",
    "ELIGIBLE": "Meets this rule and can enter the auction.",
}


def reader_html(reader: str, edition: Edition, decision: Decision, art: str) -> str:
    d = decision
    page = edition.page
    label, creative = COPY[d.winner]
    event = page.disclosed.event if page.disclosed else "No century"
    detail = "No paid ad" if d.cpm == 0 else f"₹{d.cpm} CPM"
    badge = (
        "Mismatch" if d.conflict else "Unverified" if d.unverified else d.winner.value
    )
    alert = "alert" if d.conflict or d.unverified else ""
    rationale = WHY[d.reason]
    if d.winner is Choice.PAPER and d.bids[1].reason == "FALLBACK_OFF":
        rationale += " The fallback is off."
    image = ""
    if d.winner is Choice.CENTURY:
        image = f"""style="background:linear-gradient(90deg,#041a34 0%,#041a34ca 43%,transparent 77%), url(data:image/jpeg;base64,{art}) right 50%/cover" """
    return f"""
    <article class="paper">
      <div class="between bar"><strong>Reader {escape(reader)}</strong>
        <span class="meta">{page.revision} &nbsp; / &nbsp; {event}</span></div>
      <div class="inside">
        <div class="headline">
          <div class="score"><div class="k">Asha</div><div class="runs">{edition.runs}</div></div>
          <div><div class="article">{edition.headline}</div><div class="copy">{edition.body}</div></div>
        </div>
        <div class="ad {d.winner.value}" {image}><div class="k">{label}</div><b>{creative}</b></div>
        <div class="reason {alert}"><span>{badge}</span><span>{detail}</span></div>
        <div class="rationale">{rationale}</div>
      </div>
    </article>"""


def audit_table(rows: list[dict]) -> str:
    headers = list(rows[0])
    head = "".join(f"<th scope='col'>{k}</th>" for k in headers)

    def cell(k, v):
        return f"₹{v:.3f}" if k == "Gross" else escape(str(v))

    body = "".join(
        ('<tr class="chosen">' if row.get("Decision") == "Won" else "<tr>")
        + "".join(f"<td>{cell(k, v)}</td>" for k, v in row.items())
        + "</tr>"
        for row in rows
    )
    return f"<div class='audit'><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
