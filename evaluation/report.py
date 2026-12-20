"""Small, inspectable audit. The classifier cannot import these labels."""

import json
from pathlib import Path

from contextsync.engine import Rule
from contextsync.replay import MOMENTS, context, replay, summary
from contextsync.topics import classify

from .baseline import classify as old_classify


def assess():
    items = json.loads(
        Path(__file__).with_name("headlines.json").read_text(encoding="utf-8")
    )
    out = []
    for r in items:
        title = r["headline"]
        # Zero separates unrelated captured features so sorting cannot invent phrases.
        extra = r["extra_terms"] + r["extra_phrases"]
        out.append(
            {
                "ID": r["id"],
                "Headline": title,
                "Expected": r["expected"],
                "Earlier": old_classify(title, "").topic,
                "Current": classify(title, "").topic,
                "With excerpt": classify(title, " 0 ".join(extra)).topic,
                "Added evidence": ", ".join(extra),
                "Source": r["source"],
            }
        )
    return out


def metrics(rows, which="Current"):
    relevant = sum(x["Expected"] != "Unclear" for x in rows)
    guesses = sum(x[which] != "Unclear" for x in rows)
    right = sum(x[which] != "Unclear" and x[which] == x["Expected"] for x in rows)
    return {
        "correct": right,
        "attempted": guesses,
        "wrong": guesses - right,
        "eligible": relevant,
        "abstained": len(rows) - guesses,
        "misses": sum(
            r["Expected"] != "Unclear" and r[which] == "Unclear" for r in rows
        ),
        "oos": sum(r["Expected"] == r[which] == "Unclear" for r in rows),
    }


def reference_check():
    """Independent narrow publisher alternative on the 16 default requests only.

    This check assumes the same clean inputs, prepared feed and default prices.
    It makes no claim about actual effort, integration cost or rates in the wild.
    """
    rows = []
    for exact in (False, True):
        decisions = []
        for i in range(len(MOMENTS)):
            for reader in range(2):
                c = context(i, reader)
                p = c.page
                a, b = p.disclosed, c.ledger.current
                eligible = bool(
                    a
                    and b
                    and (not exact or a.event == b.event)
                    and c.heartbeat_s <= 15
                    and 0 <= c.event_age_s <= 120
                )
                price = 0 if p.hold or not p.approved else (180 if eligible else 105)
                decisions.append(
                    {"CPM": price, "Conflict": int(price == 180 and a != b)}
                )
        control = replay(Rule.BOTH)
        rows.append(
            {
                "Method": "Local exact ID" if exact else "Local milestone flag",
                "Conflicts": sum(d["Conflict"] for d in decisions),
                "Same CPM": sum(
                    a["CPM"] == b["CPM"]
                    for a, b in zip(decisions, control, strict=True)
                ),
                "Gross": sum(i["CPM"] for i in decisions) / 1000,
            }
        )
    s = summary(replay(Rule.BOTH))
    return rows + [
        {
            "Method": "ContextSync",
            "Conflicts": s["Conflicts"],
            "Same CPM": 16,
            "Gross": s["Gross"],
        }
    ]


if __name__ == "__main__":
    data = assess()
    for k in ("Earlier", "Current", "With excerpt"):
        print(k, metrics(data, k))
    for record in reference_check():
        print(record)
