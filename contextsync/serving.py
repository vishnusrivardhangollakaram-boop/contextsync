"""From publisher revision to one display. Deterministic, offline and in memory."""

from dataclasses import asdict, dataclass, replace
from typing import Literal

from .engine import (
    DEFAULT_CAMPAIGN,
    Bid,
    Campaign,
    Choice,
    Context,
    Page,
    allocate,
    evaluate,
    safety_block,
)
from .replay import context
from .topics import SAMPLES, VOCABULARY, Classification, classify, contains, words


@dataclass(frozen=True)
class Line:
    creative: Choice
    brand: str
    copy: str
    topics: tuple[str, ...]
    cpm: int
    intents: tuple[str, ...] = ()
    risks: tuple[str, ...] = ("Recall", "Politics", "Disruption")
    exclusions: tuple[str, ...] = ()
    strong_only: bool = False

    def __post_init__(self):
        if not self.brand.strip() or not self.copy.strip() or self.cpm < 1:
            raise ValueError("A brand, a creative and a positive bid are required.")
        if not set(self.topics) <= set(VOCABULARY):
            raise ValueError("Unknown topic")
        if not self.topics and self.creative is not Choice.PAPER:
            raise ValueError("Choose at least one topic.")
        if self.creative is Choice.CUSTOM and self.brand.strip().casefold() in {
            "pocket glass",
            "hearth",
            "lakehouse",
            "stride",
            "boundary",
            "paper club",
        }:
            raise ValueError("Choose a different sponsor from the existing catalogue.")


BASE = (
    Line(
        Choice.MOBILE,
        "Pocket Glass",
        "A clearer view for your phone.",
        ("Mobile",),
        165,
    ),
    Line(
        Choice.KITCHEN,
        "Hearth",
        "Bake with our stoneware collection.",
        ("Cooking",),
        140,
    ),
    Line(Choice.TRAVEL, "Lakehouse", "Wake up beside the lake.", ("Travel",), 155),
    Line(Choice.FITNESS, "Stride", "Make room for movement.", ("Fitness",), 125),
    Line(
        Choice.GENERAL, "Boundary", "Explore our cricket collection.", ("Cricket",), 105
    ),
    Line(
        Choice.PAPER,
        "Paper Club",
        "Fresh pages. New ideas.",
        (),
        90,
        risks=("Politics",),
    ),
)
BROAD = BASE[-1]
GENERAL = BASE[-2]
LIVE = Line(
    Choice.CENTURY, "Boundary", "Asha’s century. Celebrate the 100.", ("Cricket",), 180
)
DEFAULT_AD = Line(
    Choice.CUSTOM,
    "Wayfarer",
    "Plan a lakeside escape.",
    ("Travel",),
    185,
    ("Purchase",),
)
REASONS = {
    "EDITORIAL_HOLD": "Editorial hold",
    "UNVERIFIED_PAGE": "Approval missing",
    "WRONG_TOPIC": "Other topic",
    "INTENT": "Other intent",
    "CONTEXT_RISK": "Suitability exclusion",
    "EXCLUSION": "Excluded phrase",
    "WEAK": "Stronger signal needed",
    "BELOW_FLOOR": "Below floor",
    "NO_DEMAND": "No matching bid",
    "ELIGIBLE": "Eligible",
    "UNTRUSTED": "No verified claim",
    "OUTBID": "Outbid",
    "NO_DISCLOSURE": "No current evidence",
}


@dataclass(frozen=True)
class Revision:
    story: str
    version: str
    title: str
    excerpt: str
    signals: Classification
    approved: bool
    hold: bool
    live: Context | None = None
    section: str | None = None
    basis: str = "Text only"


def ingest(
    title: str,
    body: str,
    *,
    story: str = "preview",
    version: str = "r1",
    approved: bool = True,
    hold: bool = False,
    fixture: bool = False,
    section: str | None = None,
) -> Revision:
    """Only an unchanged publisher fixture carries an event binding in the sandbox."""
    bound = fixture and (title, body) == SAMPLES["Live score"]
    if section is not None and section not in VOCABULARY:
        raise ValueError("Unmapped publisher section")
    sig = classify(title, body)
    basis = "Text only"
    if section:
        if sig.topic == section:
            basis = "Text and publisher agree"
        elif sig.topic == "Unclear" and not sig.risks:
            # A trusted, revision-bound publisher label is usable when text is sparse.
            basis = "Publisher section only"
            sig = replace(sig, topic=section, strength="Moderate")
        elif sig.topic != "Unclear":
            basis = "Conflicting section"
            sig = replace(sig, topic="Unclear", strength="Insufficient")
        else:
            basis = "Section withheld on risk"
    return Revision(
        story,
        version,
        title,
        body,
        sig,
        approved and bool((title + body).strip()),
        hold,
        context(1, 1) if bound else None,
        section,
        basis,
    )


def linked(r: Revision) -> Context | None:
    if not r.live or (r.title, r.excerpt) != SAMPLES["Live score"]:
        return None
    base = r.live
    page = replace(
        base.page,
        topic=r.signals.topic,
        approved=r.approved,
        hold=r.hold or r.signals.restricted,
    )
    return replace(base, page=page)


@dataclass(frozen=True)
class Auction:
    lines: tuple[Line, ...]
    bids: tuple[Bid, ...]
    best: Bid
    gate: str

    @property
    def line(self):
        return next(
            (line for line in self.lines if line.creative == self.best.creative), None
        )

    def table(self):
        return [
            {
                "Campaign": line.brand,
                "CPM": f"₹{bid.cpm}",
                "Decision": "Won"
                if bid == self.best
                else "Outbid"
                if bid.eligible
                else REASONS[bid.reason],
            }
            for line, bid in zip(self.lines, self.bids, strict=True)
        ]


def auction(
    r: Revision,
    *,
    extra: Line | None = None,
    floor: int = 0,
    campaign: Campaign = DEFAULT_CAMPAIGN,
) -> Auction:
    """Nominate one variant per advertiser, then share the original allocator."""
    if floor < 0:
        raise ValueError("The floor must be nonnegative.")
    if extra and extra.creative != Choice.CUSTOM:
        raise ValueError("Expected one custom line")
    sig = r.signals
    page = Page(
        r.version,
        None,
        topic=sig.topic,
        approved=r.approved,
        hold=r.hold or sig.restricted,
        story=r.story,
    )
    hard = safety_block(page)
    source = linked(r)
    sports = GENERAL
    gate = "TOPIC_ONLY"
    if source:
        check = evaluate(source, campaign)
        gate = check.reason
        if check.bids[0].eligible:
            sports = replace(LIVE, cpm=campaign.century_cpm)
        elif not campaign.fallback:
            sports = None
    lines = (
        BASE[:-2]
        + ((sports,) if sports else ())
        + (BROAD,)
        + ((extra,) if extra else ())
    )
    norm = " ".join(words(r.title)) + " / " + " ".join(words(r.excerpt))

    def admit(ad):
        why = hard
        if not why and ad.topics and sig.topic not in ad.topics:
            why = "WRONG_TOPIC"
        if not why and set(sig.risks) & set(ad.risks):
            why = "CONTEXT_RISK"
        if not why and any(
            contains(norm, " ".join(words(x))) for x in ad.exclusions if words(x)
        ):
            why = "EXCLUSION"
        if not why and ad.intents and sig.intent not in ad.intents:
            why = "INTENT"
        if not why and ad.strong_only and sig.strength != "Strong":
            why = "WEAK"
        if not why and ad.cpm < floor:
            why = "BELOW_FLOOR"
        return Bid(ad.creative, ad.cpm, why or "ELIGIBLE")

    bids = tuple(admit(x) for x in lines)
    return Auction(lines, bids, allocate(bids, hard), gate)


Change = Literal[
    "Unchanged",
    "New editorial hold",
    "Approval removed",
    "Article replaced",
    "Scorer withdraws",
]
CHANGES = (
    "Unchanged",
    "New editorial hold",
    "Approval removed",
    "Article replaced",
    "Scorer withdraws",
)


@dataclass(frozen=True)
class Delivery:
    before: Auction
    after: Auction
    initial: Revision
    rendered: Revision
    change: str
    floor: int

    def record(self):
        r = self.rendered
        return {
            "request": {
                "publisher": "dayline",
                "story": r.story,
                "slot": "summary-1",
                "revision": self.initial.version,
            },
            "policy": "contextsync-2",
            "floor_cpm_inr": self.floor,
            "initial": {
                "topic": self.initial.signals.topic,
                "winner": asdict(self.before.best),
                "event_gate": self.before.gate,
            },
            "change": self.change,
            "render": {
                "revision": r.version,
                "topic": r.signals.topic,
                "intent": r.signals.intent,
                "basis": r.basis,
                "section": r.section,
                "strength": r.signals.strength,
                "topic_scores": r.signals.scores,
                "risks": r.signals.risks,
                "approved": r.approved,
                "editorial_hold": r.hold or r.signals.restricted,
                "event_gate": self.after.gate,
                "bids": [
                    dict(brand=line.brand, **asdict(bid))
                    for line, bid in zip(self.after.lines, self.after.bids, strict=True)
                ],
                "winner": asdict(self.after.best),
                "paid_renders": int(self.after.best.cpm > 0),
            },
        }


def deliver(
    r: Revision,
    *,
    change: Change = "Unchanged",
    replacement: tuple[str, str] | None = None,
    extra: Line | None = None,
    floor: int = 0,
    campaign: Campaign = DEFAULT_CAMPAIGN,
) -> Delivery:
    if change not in CHANGES:
        raise ValueError("Unknown render change")

    def run(rev):
        return auction(rev, extra=extra, floor=floor, campaign=campaign)

    first = run(r)
    final = r
    if change == "Article replaced":
        if not replacement:
            raise ValueError("Supply a replacement title and excerpt")
        final = ingest(
            *replacement,
            story=r.story,
            version=r.version + "b",
            approved=r.approved,
            hold=r.hold,
        )
    elif change == "Approval removed":
        final = replace(r, approved=False)
    elif change == "New editorial hold":
        final = replace(r, hold=True)
    elif change == "Scorer withdraws":
        if not r.live:
            raise ValueError("No attached event")
        final = replace(r, live=replace(r.live, ledger=context(3, 1).ledger))
    # A late change never turns a previously blocked request into new paid supply.
    if first.best.cpm == 0:
        final = r
    return Delivery(
        first,
        run(final) if final != r else first,
        r,
        final,
        change if first.best.cpm else "Skipped • no initial bid",
        floor,
    )


def target(title: str, body: str, *, approved=True, hold=False, floor=0):
    r = ingest(title, body, approved=approved, hold=hold)
    d = auction(r, floor=floor)
    return r.signals, d.bids, d.best
