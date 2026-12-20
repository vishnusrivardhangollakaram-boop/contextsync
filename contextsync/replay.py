"""Small, deliberately adverse test set. Two opportunities per state."""

from dataclasses import dataclass, replace

from .engine import (
    DEFAULT_CAMPAIGN,
    Campaign,
    Choice,
    Context,
    Fact,
    Ledger,
    Page,
    Rule,
    Update,
    evaluate,
)

FIRST = Fact("E42")
SECOND = Fact("E57")


@dataclass(frozen=True)
class Edition:
    page: Page
    runs: int
    headline: str
    body: str


EDITIONS = {
    41: Edition(
        Page("r41", None), 99, "One run to go", "Asha pushes to cover and stays on 99."
    ),
    42: Edition(
        Page("r42", FIRST),
        100,
        "Asha reaches her century",
        "A single down the leg side takes her to 100.",
    ),
    43: Edition(
        Page("r43", None),
        99,
        "The scorer changes the call",
        "It was a leg bye. Asha is still on 99.",
    ),
    57: Edition(
        Page("r57", SECOND),
        100,
        "This time it counts",
        "Asha drives through cover for her hundred.",
    ),
    59: Edition(
        Page("r59", SECOND, hold=True),
        100,
        "Play stops for an injury",
        "A fielder needs medical attention.",
    ),
}


@dataclass(frozen=True)
class Moment:
    label: str
    heading: str
    detail: str
    pages: tuple[int, int]
    message: Update
    heartbeat_s: int
    event_age_s: int


MOMENTS = (
    Moment(
        "Before",
        "Asha needs one more run",
        "Neither the article nor the scorer confirms a century.",
        (41, 41),
        Update(41),
        2,
        0,
    ),
    Moment(
        "Split view",
        "The scorer confirms 100",
        "Reader A is one update behind. Both tabs have the same URL.",
        (41, 42),
        Update(42, FIRST),
        2,
        3,
    ),
    Moment(
        "Caught up",
        "Both pages now say 100",
        "The current revisions refer to the same event.",
        (42, 42),
        Update(42, FIRST),
        3,
        14,
    ),
    Moment(
        "Correction",
        "A leg bye puts Asha back on 99",
        "The scorer withdraws E42. Reader B still has the original report.",
        (43, 42),
        Update(43, retract="E42"),
        2,
        0,
    ),
    Moment(
        "Late replay",
        "An old confirmation arrives",
        "Sequence 42 arrived after 43. It cannot restore a withdrawn fact.",
        (43, 42),
        Update(42, FIRST),
        4,
        0,
    ),
    Moment(
        "New century",
        "Both pages show 100 again",
        "Only reader B has the new century, E57. Reader A still sees the retracted E42.",
        (42, 57),
        Update(57, SECOND),
        1,
        4,
    ),
    Moment(
        "Feed delay",
        "The last heartbeat was 45 seconds ago",
        "A quiet feed cannot certify a fresh claim. General ads have their own approval.",
        (57, 57),
        Update(57, SECOND),
        45,
        50,
    ),
    Moment(
        "Injury",
        "The publisher pauses commercial ads",
        "An injury report takes precedence over every bid.",
        (59, 59),
        Update(59, SECOND),
        2,
        70,
    ),
)


def context(index: int, reader: int) -> Context:
    if not 0 <= index < len(MOMENTS) or reader not in (0, 1):
        raise ValueError("Unknown state or reader")
    m = MOMENTS[index]
    state = Ledger()
    for step in MOMENTS[: index + 1]:
        state = state.apply(step.message)
    return Context(EDITIONS[m.pages[reader]].page, state, m.heartbeat_s, m.event_age_s)


def replay(rule: Rule, ad: Campaign = DEFAULT_CAMPAIGN) -> list[dict]:
    rows = []
    for i, m in enumerate(MOMENTS):
        for side in (0, 1):
            ctx = context(i, side)
            d = evaluate(ctx, ad, rule)
            rows.append(
                {
                    "State": m.label,
                    "Reader": "AB"[side],
                    "Rule": rule.value,
                    "Revision": ctx.page.revision,
                    "Page event": ctx.page.disclosed.event
                    if ctx.page.disclosed
                    else "-",
                    "Feed event": ctx.ledger.current.event
                    if ctx.ledger.current
                    else "-",
                    "Winner": d.winner.value,
                    "CPM": d.cpm,
                    "Conflict": int(d.conflict),
                    "Unverified": int(d.unverified),
                    "Reason": d.reason,
                }
            )
    return rows


def summary(rows: list[dict]) -> dict:
    return {
        "Rule": rows[0]["Rule"],
        "Century wins": sum(r["Winner"] == Choice.CENTURY.value for r in rows),
        "Conflicts": sum(r["Conflict"] for r in rows),
        "Unverified": sum(r["Unverified"] for r in rows),
        "Paid": sum(r["CPM"] > 0 for r in rows),
        "Gross": sum(r["CPM"] for r in rows) / 1000,
    }


def sandbox(
    *, edition: int, scorer: str, age: int, elapsed: int, status: str, render: str
) -> Context:
    """Independently vary publisher, trusted feed and final slot evidence."""
    picked = {
        "No century": 0,
        "E42 confirmed": 1,
        "E42 withdrawn": 3,
        "E57 confirmed": 5,
    }
    ledger = context(picked[scorer], 0).ledger
    base = EDITIONS[edition].page
    if status == "Other player":
        base = replace(base, disclosed=Fact("E42", player="Noor"))
    if status == "Other match":
        base = replace(base, match="M18", disclosed=Fact("E42", match="M18"))
    page = replace(
        base,
        approved=status != "Unknown",
        hold=status == "Editorial hold" or base.hold,
        topic="culture" if status == "Other topic" else "cricket",
    )
    return Context(
        page,
        ledger,
        age,
        elapsed,
        render == "Revision changes",
        render == "New hold",
        render == "Scorer retracts",
    )
