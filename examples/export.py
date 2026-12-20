"""Regenerate default audit files with python -m examples.export."""

import csv
import json
from pathlib import Path

from contextsync.engine import Campaign, Rule, trace
from contextsync.replay import context, replay
from contextsync.serving import DEFAULT_AD, deliver, ingest
from contextsync.topics import SAMPLES
from evaluation.report import assess


def export(target: Path) -> None:
    cases = {
        "travel": deliver(ingest(*SAMPLES["Travel"]), extra=DEFAULT_AD),
        "recall": deliver(ingest(*SAMPLES["Recall"])),
        "revision": deliver(
            ingest(*SAMPLES["Phone review"]),
            change="Article replaced",
            replacement=SAMPLES["Apple pie"],
        ),
        "live_withdrawal": deliver(
            ingest(*SAMPLES["Live score"], fixture=True), change="Scorer withdraws"
        ),
    }
    for slug, d in cases.items():
        (target / (slug + ".json")).write_text(
            json.dumps(d.record(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    checks = assess()
    with (target / "headlines.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(checks[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(checks)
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
