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
        app.button[0].click().run()
        self.assertEqual(app.session_state["moment"], "Caught up")
        app.slider(key="bid").set_value(70).run()
        self.assertEqual(app.metric[0].value, "Stationery")
        app.button[1].click().run()
        self.assertEqual(app.metric[0].value, "Century")
        self.assertEqual(app.session_state["moment"], "Split view")
        self.assertFalse(app.exception)

    def test_new_hold(self):
        self.app.radio[0].set_value("New hold").run()
        self.assertEqual(self.app.metric[0].value, "House")
        self.assertFalse(self.app.exception)

    def test_model_presets(self):
        self.app.button[3].click().run()
        self.assertEqual(self.app.slider(key="wins").value, 20)
        self.app.button[4].click().run()
        self.assertEqual(self.app.slider(key="miss").value, 50)
        self.assertFalse(self.app.exception)

    def test_editor_changes_the_live_eligibility(self):
        self.app.text_input[0].set_value("Apple pie recipe")
        self.app.text_area[0].set_value("Cinnamon and butter").run()
        self.assertFalse(self.app.exception)
        html = " ".join(block.proto.body for block in self.app.get("html"))
        self.assertIn("Winning bid of ₹140 CPM", html)
        self.app.number_input[0].set_value(200).run()
        html = " ".join(block.proto.body for block in self.app.get("html"))
        self.assertIn("No eligible bid clears the floor", html)
