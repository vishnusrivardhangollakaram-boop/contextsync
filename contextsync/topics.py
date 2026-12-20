"""Transparent contextual matching for short, English publisher excerpts.

The title and excerpt are ingest inputs, never auction request fields. Each
distinct supported token counts once. A shared, ambiguous entity such as
"apple" cannot on its own approve a campaign.
"""

import re
from dataclasses import dataclass

from .engine import Bid, Choice, Page, allocate, safety_block

VOCABULARY = {
    "Mobile": frozenset(
        [
            "camera",
            "smartphone",
            "phone",
            "iphone",
            "display",
            "phones",
            "battery",
            "lens",
            "screen",
            "zoom",
            "ios",
            "charger",
            "tablet",
            "processor",
        ]
    ),
    "Cooking": frozenset(
        [
            "cooking",
            "cinnamon",
            "apples",
            "recipe",
            "pie",
            "fruit",
            "flour",
            "kitchen",
            "butter",
            "oven",
            "bake",
            "baking",
            "sugar",
            "tart",
            "pastry",
        ]
    ),
    "Cricket": frozenset(
        [
            "cricket",
            "wicket",
            "bowler",
            "century",
            "tournament",
            "runs",
            "innings",
            "batting",
            "batter",
            "bat",
            "stumps",
            "overs",
            "boundary",
        ]
    ),
}
REVIEW_TERMS = frozenset(
    ["injury", "injuries", "fatal", "death", "killed", "tragedy", "fatalities"]
)


@dataclass(frozen=True)
class Target:
    creative: Choice
    topic: str | None
    cpm: int
    line: str
    copy: str


CATALOG = (
    Target(
        Choice.MOBILE, "Mobile", 165, "Pocket Glass", "A clearer view for your phone."
    ),
    Target(
        Choice.KITCHEN, "Cooking", 140, "Hearth", "Bake with our stoneware collection."
    ),
    Target(
        Choice.GENERAL, "Cricket", 105, "Boundary", "Explore our cricket collection."
    ),
    Target(Choice.PAPER, None, 90, "Paper Club", "Fresh pages. New ideas."),
)
SAMPLES = {
    "Apple phone": (
        "Apple phone camera tested",
        "We compare the battery, lens and screen on a new smartphone.",
    ),
    "Apple pie": (
        "Apple pie recipe",
        "Bake the fruit with cinnamon and butter in a hot oven.",
    ),
    "Cricket": (
        "Asha one run short of a century",
        "The cricket live blog reports 99 runs for the opening batter.",
    ),
    "Ambiguous": ("Apple makes the news", "Here is what we know so far."),
    "Sensitive": (
        "Cricket match interrupted",
        "Play stops after an injury to a fielder.",
    ),
}


@dataclass(frozen=True)
class Classification:
    topic: str
    scores: dict[str, int]
    matched: dict[str, list[str]]
    restricted: bool


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.casefold()))


def classify(title: str, body: str) -> Classification:
    """Require two distinct signals, score >=3 and a >=2 point lead."""
    head = tokens(title)
    rest = tokens(body) - head
    scores = {}
    matched = {}
    for topic, words in VOCABULARY.items():
        matched[topic] = sorted((head | rest) & words)
        scores[topic] = 2 * len(head & words) + len(rest & words)
    first, second = sorted(scores, key=scores.get, reverse=True)[:2]
    certain = (
        len(matched[first]) >= 2
        and scores[first] >= 3
        and scores[first] - scores[second] >= 2
    )
    return Classification(
        first if certain else "Unclear",
        scores,
        matched,
        bool((head | rest) & REVIEW_TERMS),
    )


def target(
    title: str, body: str, *, approved: bool = True, hold: bool = False, floor: int = 0
) -> tuple[Classification, tuple[Bid, ...], Bid]:
    if floor < 0:
        raise ValueError("The floor must be nonnegative.")
    result = classify(title, body)
    page = Page(
        "r1",
        None,
        story="demo",
        match="",
        topic=result.topic,
        approved=approved and bool(title.strip() or body.strip()),
        hold=hold or result.restricted,
    )
    hard = safety_block(page)

    def admit(candidate: Target) -> Bid:
        reason = hard
        if not reason and candidate.topic and candidate.topic != result.topic:
            reason = "WRONG_TOPIC"
        if not reason and candidate.cpm < floor:
            reason = "BELOW_FLOOR"
        return Bid(candidate.creative, candidate.cpm, reason or "ELIGIBLE")

    bids = tuple(map(admit, CATALOG))
    return result, bids, allocate(bids, hard)
