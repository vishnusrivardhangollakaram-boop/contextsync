import json
import unittest
from dataclasses import replace
from decimal import Decimal
from itertools import product

from contextsync.engine import Campaign, Choice
from contextsync.pilot import Pilot
from contextsync.serving import CHANGES, DEFAULT_AD, auction, deliver, ingest
from contextsync.topics import SAMPLES, classify
from evaluation.report import assess, metrics, reference_check


class PublisherTests(unittest.TestCase):
    def test_regressions(self):
        for title, body, want in [
            (*SAMPLES["Pancakes"], Choice.KITCHEN),
            (*SAMPLES["Recall"], Choice.HOUSE),
            (
                "How to cook dosa at home",
                "Ferment rice and lentils overnight. Heat a pan and spread the batter.",
                Choice.KITCHEN,
            ),
            (
                "Live score: India chase 220",
                "Rohit makes 50 off 33 balls as India move to 100 for 2.",
                Choice.GENERAL,
            ),
            (
                "The new recipe for an election victory",
                "The party struck a deal to split the pie.",
                Choice.HOUSE,
            ),
            (
                "Pacer cleared of injury before cricket tournament",
                "Team announces first-choice bowler is fit.",
                Choice.GENERAL,
            ),
            (
                "What to do when an Apple iPhone stops charging",
                "A guide to repairing USB ports.",
                Choice.MOBILE,
            ),
        ]:
            with self.subTest(title=title):
                self.assertEqual(auction(ingest(title, body)).best.creative, want)

    def test_recall_excludes_mobile_without_global_hold(self):
        a = auction(ingest("Phone battery recall", "Return the phone to the store."))
        self.assertEqual(a.bids[0].reason, "CONTEXT_RISK")
        self.assertEqual(a.best.creative, Choice.PAPER)

    def test_conflict(self):
        rev = ingest(*SAMPLES["Apple pie"], section="Mobile")
        self.assertEqual(rev.basis, "Conflicting section")
        self.assertEqual(auction(rev).best.creative, Choice.PAPER)

    def test_weak_section(self):
        rev = ingest("A guide to Lisbon", "See the city at sunrise.", section="Travel")
        self.assertEqual(rev.basis, "Publisher section only")
        self.assertEqual(auction(rev).best.creative, Choice.TRAVEL)
        self.assertEqual(
            auction(rev, extra=replace(DEFAULT_AD, intents=(), strong_only=True))
            .bids[-1]
            .reason,
            "WEAK",
        )

    def test_custom_price_and_exclusions(self):
        rev = ingest(*SAMPLES["Travel"])
        self.assertEqual(auction(rev, extra=DEFAULT_AD).best.cpm, 185)
        self.assertEqual(auction(rev, extra=replace(DEFAULT_AD, cpm=135)).best.cpm, 155)
        self.assertEqual(
            auction(rev, extra=replace(DEFAULT_AD, exclusions=("Lake Hotels",)))
            .bids[-1]
            .reason,
            "EXCLUSION",
        )
        self.assertEqual(
            auction(rev, extra=replace(DEFAULT_AD, intents=("News",))).bids[-1].reason,
            "INTENT",
        )
        self.assertEqual(auction(rev, extra=DEFAULT_AD, floor=200).best.cpm, 0)

    def test_invalid_campaign(self):
        for args in (
            {"topics": ()},
            {"topics": ("Fake",)},
            {"cpm": 0},
            {"brand": "  hearth "},
            {"copy": ""},
        ):
            with self.assertRaises(ValueError):
                replace(DEFAULT_AD, **args)

    def test_claim_requires_link(self):
        t, b = SAMPLES["Live score"]
        self.assertEqual(auction(ingest(t, b)).best.cpm, 105)
        self.assertEqual(auction(ingest(t + " changed", b, fixture=True)).best.cpm, 105)
        self.assertEqual(auction(ingest(t, b, fixture=True)).best.cpm, 180)
        self.assertEqual(
            auction(ingest(t, b, fixture=True, section="Travel")).best.cpm, 90
        )
        self.assertEqual(
            auction(ingest(t, b, fixture=True), campaign=Campaign(70)).best.cpm, 90
        )

    def test_withdrawal(self):
        r = ingest(*SAMPLES["Live score"], fixture=True)
        d = deliver(r, change="Scorer withdraws")
        self.assertEqual(
            (d.before.best.cpm, d.after.best.cpm, d.after.gate), (180, 105, "REVOKED")
        )
        self.assertEqual(
            deliver(
                r, change="Scorer withdraws", campaign=Campaign(fallback=False)
            ).after.best.cpm,
            90,
        )
        self.assertEqual(
            deliver(r, change="Scorer withdraws", floor=150).after.best.cpm, 0
        )

    def test_one_billable_outcome(self):
        r = ingest(*SAMPLES["Travel"])
        d = deliver(
            r,
            change="Article replaced",
            replacement=SAMPLES["Apple pie"],
            extra=DEFAULT_AD,
        )
        self.assertEqual((d.before.best.cpm, d.after.best.cpm), (185, 140))
        self.assertEqual(d.record()["render"]["paid_renders"], 1)
        self.assertNotIn("Udaipur", json.dumps(d.record()))
        self.assertNotIn("Bake the fruit", json.dumps(d.record()))
        for state in ("New editorial hold", "Approval removed"):
            self.assertEqual(
                deliver(r, change=state).record()["render"]["paid_renders"], 0
            )

    def test_matrix(self):
        checked = 0
        for sample, approved, hold, floor, custom, section in product(
            SAMPLES,
            (True, False),
            (True, False),
            (0, 90, 165, 220),
            (None, DEFAULT_AD),
            (None, "Travel", "Cooking"),
        ):
            r = ingest(
                *SAMPLES[sample],
                fixture=sample == "Live score",
                approved=approved,
                hold=hold,
                section=section,
            )
            for change in CHANGES if r.live else CHANGES[:-1]:
                d = deliver(
                    r,
                    extra=custom,
                    change=change,
                    replacement=SAMPLES["Travel"],
                    floor=floor,
                )
                self.assertIn(d.record()["render"]["paid_renders"], [0, 1])
                if (
                    hold
                    or not approved
                    or r.signals.restricted
                    or change in ("New editorial hold", "Approval removed")
                ):
                    self.assertEqual(d.after.best.cpm, 0)
                if d.after.best.cpm:
                    self.assertGreaterEqual(d.after.best.cpm, floor)
                    self.assertEqual(
                        d.after.best.cpm, max(b.cpm for b in d.after.bids if b.eligible)
                    )
                checked += 1
        self.assertEqual(checked, 3936)

    def test_specific_phrase(self):
        self.assertEqual(classify("phone camera", "oven bake pie").topic, "Mobile")


class EvaluationTests(unittest.TestCase):
    def test_default_pilot(self):
        self.assertEqual(Pilot().delta, Decimal(".65"))
        self.assertEqual(Pilot().threshold, 68)
        self.assertEqual(Pilot(upgrades=67).delta, 0)
        self.assertEqual(Pilot(lost=25).delta, Decimal("-.25"))
        self.assertIsNone(Pilot(targeted=90).threshold)
        with self.assertRaises(ValueError):
            Pilot(upgrades=1000, lost=1)

    def test_excerpt_check(self):
        rows = assess()
        pair = metrics(rows, "With excerpt")
        self.assertEqual(
            (pair["correct"], pair["misses"], pair["wrong"], pair["oos"]), (13, 2, 0, 3)
        )
        self.assertEqual(
            [r["ID"] for r in rows if r["Expected"] != r["With excerpt"]], [9, 13]
        )

    def test_published_numbers(self):
        rows = assess()
        self.assertEqual(len(rows), 18)
        self.assertEqual(metrics(rows, "Earlier")["correct"], 1)
        self.assertEqual(
            metrics(rows),
            {
                "correct": 8,
                "attempted": 8,
                "wrong": 0,
                "eligible": 15,
                "abstained": 10,
                "misses": 7,
                "oos": 3,
            },
        )
        self.assertEqual([r["Same CPM"] for r in reference_check()], [15, 16, 16])
