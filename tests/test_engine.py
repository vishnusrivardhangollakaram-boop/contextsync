import json
import unittest
from dataclasses import replace
from decimal import Decimal
from itertools import product

from contextsync.economics import Inventory, Mix
from contextsync.engine import Campaign, Choice, Ledger, Rule, Update, evaluate, trace
from contextsync.replay import FIRST, SECOND, context, replay, sandbox, summary


class TargetingTest(unittest.TestCase):
    def test_two_tabs_share_a_url(self):
        a, b = context(1, 0), context(1, 1)
        self.assertEqual(a.page.story, b.page.story)
        self.assertEqual(evaluate(a).winner, Choice.GENERAL)
        self.assertEqual(evaluate(b).winner, Choice.CENTURY)

    def test_late_messages_and_duplicate_confirmations(self):
        seen = Ledger().apply(Update(42, FIRST))
        revoked = seen.apply(Update(43, retract="E42"))
        self.assertEqual(seen.apply(Update(42, FIRST)), seen)
        for seq in (41, 42, 43, 44):
            self.assertIsNone(revoked.apply(Update(seq, FIRST)).current)
        self.assertEqual(revoked.apply(Update(57, SECOND)).current, SECOND)
        self.assertEqual(evaluate(context(4, 1)).reason, "REVOKED")

    def test_identical_scores_with_different_events(self):
        self.assertEqual(evaluate(context(5, 0)).reason, "REVOKED")
        self.assertEqual(evaluate(context(5, 1)).winner, Choice.CENTURY)

    def test_freshness_and_window_are_independent(self):
        current = replace(context(1, 1), heartbeat_s=15, event_age_s=120)
        self.assertEqual(evaluate(current).winner, Choice.CENTURY)
        self.assertEqual(
            evaluate(replace(current, heartbeat_s=16)).reason, "STALE_FEED"
        )
        self.assertEqual(evaluate(replace(current, event_age_s=121)).reason, "EXPIRED")
        self.assertEqual(
            evaluate(replace(current, heartbeat_s=-1)).reason, "STALE_FEED"
        )

    def test_end_of_auction(self):
        for flag, expected in [
            ("changed", "REVISION_CHANGED"),
            ("final_retraction", "LATE_RETRACTION"),
        ]:
            d = evaluate(replace(context(1, 1), **{flag: True}))
            self.assertTrue(d.retry)
            self.assertEqual((d.reason, d.cpm), (expected, 105))
        self.assertEqual(evaluate(replace(context(1, 1), final_hold=True)).cpm, 0)

    def test_independent_winner_and_tie(self):
        self.assertEqual(
            evaluate(context(1, 0), Campaign(fallback=False)).winner, Choice.PAPER
        )
        self.assertEqual(evaluate(context(1, 1), Campaign(85)).winner, Choice.PAPER)
        self.assertEqual(evaluate(context(1, 1), Campaign(90)).winner, Choice.CENTURY)

    def test_topic_player_and_match(self):
        for status, winner in [
            ("Unknown", Choice.HOUSE),
            ("Other topic", Choice.PAPER),
            ("Other player", Choice.GENERAL),
            ("Other match", Choice.GENERAL),
        ]:
            c = sandbox(
                edition=42,
                scorer="E42 confirmed",
                age=2,
                elapsed=2,
                status=status,
                render="Unchanged",
            )
            self.assertEqual(evaluate(c).winner, winner)

    def test_replay_totals(self):
        targets = [(0, 0, 0, 1470), (9, 3, 2, 2145), (6, 2, 0, 1920), (4, 0, 0, 1770)]
        for rule, expected in zip(Rule, targets, strict=True):
            s = summary(replay(rule))
            self.assertEqual(s["Paid"], 14)
            self.assertEqual(
                (
                    s["Century wins"],
                    s["Conflicts"],
                    s["Unverified"],
                    round(s["Gross"] * 1000),
                ),
                expected,
            )

    def test_no_profile_needed(self):
        t = trace(context(4, 1), Campaign(), Rule.BOTH)
        self.assertEqual(set(t["request"]), {"publisher", "slot", "story", "revision"})
        self.assertEqual(json.loads(json.dumps(t))["scorer"]["revoked"], ["E42"])

    def test_policy_invariants_across_7680_combinations(self):
        cases = 0
        for i, side, rule, price, age, fallback, changed, approved in product(
            range(8),
            range(2),
            Rule,
            (65, 90, 105, 180, 300),
            (5, 15, 50),
            (True, False),
            (True, False),
            (True, False),
        ):
            base = context(i, side)
            ctx = replace(
                base, page=replace(base.page, approved=approved), changed=changed
            )
            d = evaluate(ctx, Campaign(price, fallback, age), rule)
            self.assertFalse(d.bids[0].eligible and d.bids[1].eligible)
            if i == 7 or not approved:
                self.assertEqual(d.cpm, 0)
            if not fallback:
                self.assertNotEqual(d.winner, Choice.GENERAL)
            if rule == Rule.BOTH:
                self.assertFalse(d.conflict or d.unverified)
                if d.winner is Choice.CENTURY:
                    self.assertEqual(ctx.page.disclosed, ctx.ledger.current)
                    self.assertFalse(changed)
            cases += 1
        self.assertEqual(cases, 7680)


class EconomicsTest(unittest.TestCase):
    def test_base_and_downside(self):
        self.assertEqual(Mix().net, Decimal("110.20"))
        self.assertEqual(Mix(20).change, Decimal("-0.80"))
        self.assertEqual(Mix(empty=50).change, Decimal("-0.05"))

    def test_first_strict_improvement(self):
        self.assertEqual(Mix().needed, 31)
        self.assertLess(Mix(30).change, 0)
        self.assertGreater(Mix(31).change, 0)
        self.assertEqual(Mix(cost=Decimal("1.95")).needed, 31)
        self.assertIsNone(Mix(rate=105).needed)

    def test_bad_counts(self):
        with self.assertRaises(ValueError):
            Mix(900, paper=120)
        with self.assertRaises(ValueError):
            Mix(-10)
        with self.assertRaises(ValueError):
            Campaign(0)


class InventoryTest(unittest.TestCase):
    def test_one_moment_and_bundle(self):
        one = Inventory()
        self.assertAlmostEqual(float(one.wins), 6 + 2 / 3)
        self.assertAlmostEqual(float(one.expected_change(Mix())), -1.8)
        self.assertAlmostEqual(float(Inventory(windows=5).expected_change(Mix())), 0.2)

    def test_normalize_bursts_and_cap(self):
        self.assertEqual(Inventory(windows=45, traffic_factor=Decimal(3)).inside, 750)
        self.assertEqual(Inventory(windows=0).wins, 0)
        with self.assertRaises(ValueError):
            Inventory(windows=91)

    def test_cannot_sell_unavailable_slots(self):
        x = Inventory(windows=90, alignment_pct=100, paid_win_pct=100)
        self.assertEqual(x.expected_change(Mix()), Mix(980).change)
