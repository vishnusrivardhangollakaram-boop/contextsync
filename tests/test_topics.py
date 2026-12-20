import unittest

from contextsync.engine import Choice
from contextsync.topics import SAMPLES, classify, target


class ContextTests(unittest.TestCase):
    def test_same_word_different_context(self):
        for sample, expected in zip(
            SAMPLES,
            [Choice.MOBILE, Choice.KITCHEN, Choice.GENERAL, Choice.PAPER, Choice.HOUSE],
            strict=True,
        ):
            self.assertEqual(target(*SAMPLES[sample])[2].creative, expected)

    def test_repetition_and_close_scores_do_not_qualify(self):
        for h, b in [("phone phone phone", "phone"), ("phone camera", "oven bake pie")]:
            self.assertEqual(classify(h, b).topic, "Unclear")

    def test_approval_cannot_be_overridden_by_price(self):
        for kw in [{"approved": False}, {"hold": True}, {"floor": 170}]:
            self.assertEqual(target(*SAMPLES["Apple phone"], **kw)[2].cpm, 0)
        self.assertEqual(target("", "")[2].cpm, 0)

    def test_winner_uses_price_after_eligibility(self):
        _, bids, winner = target(*SAMPLES["Apple pie"])
        self.assertEqual(bids[0].reason, "WRONG_TOPIC")
        self.assertEqual(winner.cpm, 140)
        self.assertTrue(bids[-1].eligible)

    def test_threshold_boundaries(self):
        self.assertEqual(classify("camera", "lens").topic, "Mobile")
        self.assertEqual(classify("", "camera lens").topic, "Unclear")
        self.assertEqual(classify("phone", "lens pie").topic, "Mobile")
        self.assertEqual(classify("", "BATTER runs boundary").topic, "Cricket")
