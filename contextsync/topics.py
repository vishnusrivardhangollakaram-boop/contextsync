"""Explainable, deterministic English article classifier for a small display pilot.

The decision is a rank of evidence, not a calibrated probability. No user profile,
model API or URL fetch. Typed text can suggest a topic but cannot certify a fact.
"""

import re
from dataclasses import dataclass

# Keep weak words such as "runs", "batter", "screen" and "recipe" ambiguous
# unless the article also contains independent evidence or a precise phrase.
WORDS = {
    "Mobile": "camera phone smartphone iphone phones battery lens screen zoom ios charger tablet processor android sim pixel samsung charging handset mobile phones galaxy oneplus xiaomi oppo vivo motorola smartphone smartphones ipad display",
    "Cooking": "cooking cinnamon apples recipe pie fruit flour kitchen butter oven bake baking sugar tart pastry pancake pancakes spoon whisk mixture skillet dosa lentils chutney masala curry cook rice ferment sauce spices pan soup cake dinner chicken breakfast bread dough salt dal garlic pasta salad recipes tomato tomatoes chocolate cheese oil milk onions potato potatoes egg eggs sandwich vegan biryani",
    "Travel": "hotel trip itinerary airport rooms resort flight flights tourism accommodation beach udaipur stay vacation sightseeing hostel getaway palace holiday sightseeing weekend travel hotels destination tourist tourists lodge train booking homestay backpacking honeymoon trek railway airfares airlines visa visit rajasthan goa kerala",
    "Fitness": "workout workouts treadmill marathon gym fitness yoga dumbbells stretching strength cardio squat squats training exercise exercises muscles running runner runners jogging pilates reps weights stretches lifting kettlebell hiit",
    "Cricket": "cricket wicket wickets bowler batting century tournament runs innings batter bat stumps overs boundary over odi t20 ipl rohit kohli test bowled pacer sixes batsman batsmen ball balls chase scoreboard toss bcci bowling lbw fours fielder partnership captain",
}
VOCABULARY = {k: frozenset(s.split()) for k, s in WORDS.items()}
PHRASES = {
    "Mobile": (
        "mobile phone",
        "battery life",
        "phone camera",
        "camera phone",
        "phone battery",
        "iphone review",
        "screen protector",
        "usb port",
        "charging port",
        "android phone",
        "fast charging",
        "smartphone review",
    ),
    "Cooking": (
        "pancake batter",
        "dosa batter",
        "cake batter",
        "how to cook",
        "apple pie",
        "how to bake",
        "bread recipe",
        "olive oil",
        "baking powder",
        "frying pan",
        "mixing bowl",
    ),
    "Travel": (
        "where to stay",
        "book a room",
        "things to do",
        "city guide",
        "travel guide",
        "places to visit",
        "air travel",
        "round trip",
        "lake pichola",
    ),
    "Fitness": (
        "home workout",
        "half marathon",
        "weight training",
        "running shoes",
        "strength training",
        "yoga poses",
        "build muscle",
        "body weight",
        "push ups",
    ),
    "Cricket": (
        "live score",
        "one day international",
        "test match",
        "run chase",
        "cricket world cup",
        "player of the match",
        "world test championship",
        "test series",
        "hat trick",
        "super over",
    ),
}
ANCHORS = {
    "Mobile": {
        "iphone",
        "smartphone",
        "android",
        "oneplus",
        "ipad",
        "handset",
        "smartphones",
    },
    "Cooking": {"dosa", "biryani", "pancakes", "chutney", "omelette", "risotto"},
    "Travel": {"itinerary", "hotels", "hotel", "homestay", "sightseeing", "airfares"},
    "Fitness": {"workout", "yoga", "pilates", "treadmill", "hiit", "squats"},
    "Cricket": {"cricket", "wicket", "wickets", "ipl", "t20", "bcci", "odi", "lbw"},
}
RISK = {
    "Recall": (
        "recall",
        "recalls",
        "recalled",
        "safety notice",
        "fire risk",
        "overheating",
        "exploding",
    ),
    "Disruption": (
        "cancellation",
        "cancelled",
        "cancellations",
        "strike",
        "closed",
        "delay",
        "delays",
        "stranded",
        "sold out",
        "grounded",
        "closure",
    ),
    "Politics": (
        "election",
        "elections",
        "minister",
        "parliament",
        "political",
        "voting",
        "presidential",
        "ballot",
        "campaign rally",
    ),
    "Emergency": (
        "injury",
        "injured",
        "injuries",
        "death",
        "deaths",
        "dead",
        "fatal",
        "killed",
        "tragedy",
        "fatalities",
        "fire",
        "fires",
        "flood",
        "disaster",
        "explosion",
        "hurricane",
        "earthquake",
        "crash",
        "attack",
        "violence",
        "wildfire",
    ),
}
INTENTS = ("Research", "Purchase", "How-to", "News", "General")
SAMPLES = {
    "Phone review": (
        "Apple phone camera tested",
        "We compare the battery, lens and screen on a new smartphone.",
    ),
    "Apple pie": (
        "Apple pie recipe",
        "Bake the fruit with cinnamon and butter in a hot oven.",
    ),
    "Travel": (
        "Where to stay in Udaipur",
        "Compare lake hotels and book a room near the palace for a weekend trip.",
    ),
    "Fitness": (
        "A home workout for beginners",
        "Try a short strength routine with squats and dumbbells.",
    ),
    "Pancakes": (
        "How to fix pancake batter that runs off the spoon",
        "Whisk in a little more flour until the mixture thickens.",
    ),
    "Recall": (
        "Phone battery recall after multiple fires",
        "Customers should switch off the smartphone and return it to the manufacturer.",
    ),
    "Ambiguous": ("Apple makes the news", "Here is what we know so far."),
    "Cricket": (
        "Asha one run short of a century",
        "The cricket live blog reports 99 runs for the opening batter.",
    ),
    "Live score": (
        "Cricket live score • Asha reaches her century",
        "A single down the leg side takes her to 100.",
    ),
    "Sensitive": (
        "Cricket match interrupted",
        "Play stops after an injury to a fielder.",
    ),
}


def words(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.casefold())


def contains(normalized: str, term: str) -> bool:
    return " " + term + " " in " " + normalized + " "


def has_any(normalized, terms):
    return any(contains(normalized, x) for x in terms)


@dataclass(frozen=True)
class Classification:
    topic: str
    scores: dict[str, int]
    matched: dict[str, list[str]]
    restricted: bool
    strength: str
    intent: str
    risks: tuple[str, ...]
    phrases: tuple[str, ...]
    margin: int


def classify(title: str, body: str) -> Classification:
    headline = " ".join(words(title))
    excerpt = " ".join(words(body))
    both = headline + " / " + excerpt
    head = set(headline.split())
    all_words = head | set(excerpt.split())
    risk_text = re.sub(
        r"\b(?:cleared of (?:an? )?|no |without (?:an? )?|free of )(?:injuries|injury)\b",
        " ",
        both,
    )
    risks = tuple(k for k, terms in RISK.items() if has_any(risk_text, terms))
    intent = next(
        (
            k
            for k, terms in (
                (
                    "Purchase",
                    (
                        "book",
                        "reserve",
                        "buy",
                        "order",
                        "shop",
                        "discount",
                        "deals",
                        "prices",
                        "purchase",
                    ),
                ),
                (
                    "News",
                    (
                        "breaking",
                        "recall",
                        "announces",
                        "live score",
                        "reports",
                        "news",
                        "election",
                        "injury",
                    ),
                ),
                (
                    "How-to",
                    (
                        "how to",
                        "recipe",
                        "bake",
                        "cook",
                        "tips",
                        "beginners",
                        "workout",
                        "guide",
                    ),
                ),
                (
                    "Research",
                    (
                        "review",
                        "tested",
                        "vs",
                        "versus",
                        "test",
                        "compare",
                        "comparison",
                        "best",
                        "where to stay",
                    ),
                ),
            )
            if has_any(both, terms)
        ),
        "General",
    )
    scores = {}
    matched = {}
    phrases = {}
    for k, terms in VOCABULARY.items():
        hits = all_words & (terms | ANCHORS[k])
        matched[k] = sorted(hits)
        phrases[k] = tuple(p for p in PHRASES[k] if contains(both, p))
        scores[k] = (
            len(hits)
            + len(head & hits)
            + 3 * len(phrases[k])
            + int(bool(hits & ANCHORS[k]))
        )
    first, runner = sorted(scores, key=scores.get, reverse=True)[:2]
    margin = scores[first] - scores[runner]
    evidence = set(matched[first])
    valid = (
        len(evidence) >= 2 or bool(evidence & ANCHORS[first]) or bool(phrases[first])
    )
    if first == "Cricket" and not (
        evidence
        - {
            "runs",
            "batter",
            "bat",
            "ball",
            "balls",
            "over",
            "test",
            "chase",
            "captain",
            "tournament",
            "boundary",
        }
        or phrases[first]
    ):
        valid = False
    if "Politics" in risks:
        valid = False
    accepted = valid and scores[first] >= 3 and margin >= 2
    strength = (
        ("Strong" if scores[first] >= 6 and margin >= 3 else "Moderate")
        if accepted
        else "Insufficient"
    )
    return Classification(
        first if accepted else "Unclear",
        scores,
        matched,
        "Emergency" in risks,
        strength,
        intent,
        risks,
        phrases[first],
        margin,
    )
