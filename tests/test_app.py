import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "streamlit_app.py"


class DashboardTest(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(APP), default_timeout=15).run()
        self.assertFalse(self.app.exception)

    def test_replay_and_settings(self):
        app = self.app
        self.assertEqual(app.session_state["moment"], "Split view")
        app.button(key="advance").click().run()
        self.assertEqual(app.session_state["moment"], "Caught up")
        app.slider(key="bid").set_value(70).run()
        self.assertEqual(app.metric[0].value, "Stationery")
        app.button(key="reset_live").click().run()
        self.assertEqual(app.metric[0].value, "Century")
        self.assertEqual(app.session_state["moment"], "Split view")
        self.assertFalse(app.exception)

    def test_new_hold(self):
        self.app.radio[0].set_value("New hold").run()
        self.assertEqual(self.app.metric[0].value, "House")
        self.assertFalse(self.app.exception)

    def test_guardrails_have_priority(self):
        self.assertTrue(
            any("1.5 percentage points" in w.value for w in self.app.warning)
        )
        self.app.slider(key="lost").set_value(5).run()
        self.assertTrue(
            any("modeled fill and yield checks pass" in w.value for w in self.app.info)
        )

    def test_economics_sensitivity(self):
        self.app.slider(key="lost").set_value(25).run()
        self.assertIn("−₹0.25", self.outputs())

    def outputs(self):
        return " ".join(block.proto.body for block in self.app.get("html"))

    def save(self):
        next(
            b for b in self.app.button if b.label == "Save test campaign"
        ).click().run()
        self.assertFalse(self.app.exception)

    def test_advertiser_path(self):
        self.save()
        self.assertEqual(self.app.session_state["sample"], "Travel")
        self.assertFalse(any("Session State API" in w.value for w in self.app.warning))
        self.assertIn("Winning bid of ₹185 CPM", self.outputs())
        self.app.text_input(key="phrases").set_value("lake hotels")
        self.save()
        self.assertIn("Winning bid of ₹155 CPM", self.outputs())
        self.assertIn("Excluded phrase", self.outputs())

    def test_rejected_campaign(self):
        self.app.multiselect(key="topics").set_value([])
        self.save()
        self.assertTrue(self.app.error)
        self.assertNotIn("line", self.app.session_state)

    def test_replacement(self):
        self.app.selectbox(key="switch_Phone reviewFalse").set_value(
            "Article replaced"
        ).run()
        self.assertIn("Winning bid of ₹140 CPM", self.outputs())
        self.assertFalse(self.app.exception)

    def test_editor_changes_the_live_eligibility(self):
        self.app.text_input[0].set_value("Apple pie recipe")
        self.app.text_area[0].set_value("Cinnamon and butter").run()
        self.assertFalse(self.app.exception)
        html = " ".join(block.proto.body for block in self.app.get("html"))
        self.assertIn("Winning bid of ₹140 CPM", html)
        self.app.number_input[0].set_value(200).run()
        html = " ".join(block.proto.body for block in self.app.get("html"))
        self.assertTrue(
            any("No eligible bid clears the floor" in w.value for w in self.app.warning)
        )
