"""Pure policy engine. All prices are integer INR per thousand paid renders.

The caller resolves the actual editorial block from the publisher and loads
ordered scorer state before calling this module. No I/O occurs during selection.
"""

from dataclasses import asdict, dataclass, field
from enum import StrEnum


class Rule(StrEnum):
    TOPIC = "Category"
    PAGE = "Page tag"
    FEED = "Feed only"
    BOTH = "ContextSync"


class Choice(StrEnum):
    CENTURY = "Century"
    GENERAL = "Cricket"
    PAPER = "Stationery"
    HOUSE = "House"
    MOBILE = "Mobile"
    KITCHEN = "Kitchen"
    TRAVEL = "Travel"
    FITNESS = "Fitness"
    CUSTOM = "Advertiser"


@dataclass(frozen=True)
class Fact:
    event: str
    match: str = "M17"
    player: str = "Asha"
    kind: str = "century"


@dataclass(frozen=True)
class Update:
    sequence: int
    confirm: Fact | None = None
    retract: str | None = None


@dataclass(frozen=True)
class Ledger:
    """One match, player and milestone stream. Updates are full snapshots."""

    sequence: int = 0
    current: Fact | None = None
    revoked: frozenset[str] = field(default_factory=frozenset)

    def apply(self, update: Update) -> "Ledger":
        if update.sequence <= self.sequence:
            return self
        revoked = self.revoked
        if update.retract:
            revoked = revoked | {update.retract}
        current = update.confirm
        if current and current.event in revoked:
            current = None
        return Ledger(update.sequence, current, revoked)


@dataclass(frozen=True)
class Page:
    revision: str
    disclosed: Fact | None
    topic: str = "cricket"
    match: str = "M17"
    approved: bool = True
    hold: bool = False
    story: str = "live-M17"
    slot: str = "summary-1"


@dataclass(frozen=True)
class Context:
    page: Page
    ledger: Ledger
    heartbeat_s: int
    event_age_s: int
    # A final publisher signal can invalidate the winning creative.
    changed: bool = False
    final_hold: bool = False
    final_retraction: bool = False


@dataclass(frozen=True)
class Campaign:
    century_cpm: int = 180
    fallback: bool = True
    max_heartbeat_s: int = 15
    window_s: int = 120
    player: str = "Asha"
    match: str = "M17"

    def __post_init__(self):
        if min(self.century_cpm, self.max_heartbeat_s, self.window_s) <= 0:
            raise ValueError("Bid, heartbeat limit and window must be positive.")

    def accepts(self, fact: Fact | None) -> bool:
        return bool(
            fact
            and fact.match == self.match
            and fact.player == self.player
            and fact.kind == "century"
            and fact.event
        )


@dataclass(frozen=True)
class Bid:
    creative: Choice
    cpm: int
    reason: str

    @property
    def eligible(self) -> bool:
        return self.reason == "ELIGIBLE"


@dataclass(frozen=True)
class Decision:
    winner: Choice
    cpm: int
    bids: tuple[Bid, ...]
    reason: str
    conflict: bool = False
    unverified: bool = False
    retry: bool = False


def safety_block(page: Page, final_hold: bool = False) -> str:
    """Editorial policy and publisher approval always precede pricing."""
    if page.hold or final_hold:
        return "EDITORIAL_HOLD"
    if (
        not page.approved
        or not page.revision
        or not page.story
        or page.slot != "summary-1"
    ):
        return "UNVERIFIED_PAGE"
    return ""


def allocate(bids: tuple[Bid, ...], hard: str = "") -> Bid:
    """Shared stand-in for existing allocation. Stable order breaks equal bids."""
    if hard:
        return Bid(Choice.HOUSE, 0, hard)
    return max(
        (b for b in bids if b.eligible),
        key=lambda b: b.cpm,
        default=Bid(Choice.HOUSE, 0, "NO_DEMAND"),
    )


DEFAULT_CAMPAIGN = Campaign()


def evaluate(
    ctx: Context, campaign: Campaign = DEFAULT_CAMPAIGN, rule: Rule = Rule.BOTH
) -> Decision:
    """Respect hard blocks, nominate one sponsor variant, then rank equal-priority bids.

    The page and feed baselines intentionally omit a check in offline simulation.
    Safety holds apply to every rule. A retry models a safe cricket revision
    with no claim. An unknown or held final page cannot receive paid demand.
    """
    p, f, ad = ctx.page, ctx.ledger, campaign
    if not isinstance(rule, Rule):
        raise TypeError("Unknown rule")
    hard = safety_block(p, ctx.final_hold)
    topic = "" if p.topic.strip().casefold() == "cricket" else "WRONG_TOPIC"
    match = "" if p.match == ad.match else "WRONG_MATCH"
    page_ok = ad.accepts(p.disclosed)
    fresh = 0 <= ctx.heartbeat_s <= ad.max_heartbeat_s
    in_window = 0 <= ctx.event_age_s <= ad.window_s
    same = page_ok and p.disclosed == f.current
    needs_feed = rule in (Rule.BOTH, Rule.FEED)
    needs_page = rule in (Rule.BOTH, Rule.PAGE)
    reason = hard or topic or match
    if not reason:
        if rule is Rule.TOPIC:
            reason = "CATEGORY_ONLY"
        elif needs_feed and not fresh:
            reason = "STALE_FEED"
        elif (
            needs_feed and p.disclosed and p.disclosed.event in f.revoked and needs_page
        ):
            reason = "REVOKED"
        elif needs_feed and not ad.accepts(f.current):
            reason = "NO_CONFIRMATION"
        elif needs_feed and not in_window:
            reason = "EXPIRED"
        elif needs_page and not page_ok:
            reason = "MISSING_DISCLOSURE"
        elif rule is Rule.BOTH and not same:
            reason = "DIFFERENT_EVENT"

    # The sponsor chooses its precise message first. A lower bid can still lose.
    retry = (
        not reason and (ctx.changed or ctx.final_retraction) and ad.century_cpm >= 90
    )
    if retry:
        reason = "LATE_RETRACTION" if ctx.final_retraction else "REVISION_CHANGED"
    broad = hard or topic
    if not broad:
        if not reason:
            broad = "VARIANT_SELECTED"
        elif not ad.fallback:
            broad = "FALLBACK_OFF"
    bids = (
        Bid(Choice.CENTURY, ad.century_cpm, reason or "ELIGIBLE"),
        Bid(Choice.GENERAL, 105, broad or "ELIGIBLE"),
        Bid(Choice.PAPER, 90, hard or "ELIGIBLE"),
    )
    best = allocate(bids, hard)
    precise = best.creative is Choice.CENTURY
    # Evaluate each baseline against the same evidence, independently of selection.
    conflict = precise and fresh and not same
    unknown = precise and (not fresh or (not in_window and same))
    explanation = reason or (
        "OUTBID"
        if not precise
        else "CONFLICT"
        if conflict
        else "UNVERIFIED"
        if unknown
        else "MATCH"
    )
    return Decision(
        best.creative, best.cpm, bids, explanation, conflict, unknown, retry
    )


def trace(ctx: Context, ad: Campaign, rule: Rule) -> dict:
    """Auditable, JSON-safe demo trace with no reader identifier or article body."""
    return {
        "policy": "1.0",
        "rule": rule.value,
        "request": {
            "publisher": "matchdesk",
            "story": ctx.page.story,
            "slot": ctx.page.slot,
            "revision": ctx.page.revision,
        },
        "resolved_block": asdict(ctx.page),
        "scorer": {
            **asdict(ctx.ledger),
            "revoked": sorted(ctx.ledger.revoked),
            "heartbeat_age_s": ctx.heartbeat_s,
            "event_age_s": ctx.event_age_s,
        },
        "campaign": asdict(ad),
        "render_guard": {
            "changed": ctx.changed,
            "hold": ctx.final_hold,
            "withdrawn": ctx.final_retraction,
        },
        "response": asdict(evaluate(ctx, ad, rule)),
    }
