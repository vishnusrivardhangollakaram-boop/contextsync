"""Regenerate default audit files with python -m examples.export."""

import csv
import json
from pathlib import Path

from contextsync.engine import Campaign, Rule, trace
from contextsync.replay import context, replay


def export(target: Path) -> None:
    rows = [r for rule in Rule for r in replay(rule)]
    with (target / "replay.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for name, i, k in [
        ("delayed", 1, 0),
        ("current", 1, 1),
        ("withdrawn", 3, 1),
        ("new_event", 5, 0),
    ]:
        payload = trace(context(i, k), Campaign(), Rule.BOTH)
        (target / (name + ".json")).write_text(
            json.dumps(payload, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    export(Path(__file__).resolve().parent)
