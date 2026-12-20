"""Transparent contextual matching for short, English publisher excerpts.

The title and excerpt are ingest inputs, never auction request fields. Each
distinct supported token counts once. A shared, ambiguous entity such as
"apple" cannot on its own approve a campaign.
"""

import re
from dataclasses import dataclass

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
