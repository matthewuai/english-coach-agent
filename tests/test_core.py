import os
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

os.environ["COACH_DATA"] = tempfile.mkdtemp()

from coach import adaptive, banks, placement, reports, sessions, srs  # noqa: E402
from coach.privacy import redact  # noqa: E402


class T(unittest.TestCase):
    def setUp(self):
        d = Path(tempfile.mkdtemp())
        os.environ["COACH_DATA"] = str(d)

    def test_srs_progression_and_lapse(self):
        c = srs.new_card(date(2026, 1, 1))
        c = srs.review(c, 5, date(2026, 1, 1)); self.assertEqual(c["interval"], 1)
        c = srs.review(c, 5, date(2026, 1, 2)); self.assertEqual(c["interval"], 6)
        c = srs.review(c, 4, date(2026, 1, 8)); self.assertGreater(c["interval"], 6)
        c = srs.review(c, 1, date(2026, 2, 1)); self.assertEqual(c["interval"], 1); self.assertEqual(c["lapses"], 1)
        self.assertGreaterEqual(c["ease"], 1.3)

    def test_error_bank_recurring(self):
        for _ in range(3):
            banks.log_error("grammar", "article", "I sent email", "I sent an email")
        rec = banks.recurring_errors()
        self.assertEqual(rec[0]["key"], "grammar:article"); self.assertEqual(rec[0]["count"], 3)

    def test_no_fabrication_guards(self):
        with self.assertRaises(ValueError):
            banks.log_error("pronunciation", "th", "tink", "think", source="chat")
        with self.assertRaises(ValueError):
            banks.log_error("grammar", "x", "", "y")
        sessions.start("daily_conversation")
        with self.assertRaises(ValueError):
            sessions.end("s", scores={"accuracy": 4})  # no evidence
        sessions.end("s", scores={"accuracy": 4}, evidence={"accuracy": "quote"})
        with self.assertRaises(ValueError):
            placement.record("listening", {"accuracy": 3}, "e", source="chat")

    def test_placement_level_only_when_complete(self):
        placement.record("grammar_vocab", {"range": 4, "accuracy": 3.5}, "35/40", 40, 35)
        self.assertIsNone(sessions.load_profile()["assessed_level"])
        for sec in ("reading", "writing", "speaking_interaction"):
            placement.record(sec, {"range": 4, "accuracy": 3.5, "coherence": 4}, "evidence")
        self.assertEqual(sessions.load_profile()["assessed_level"], "C1")  # mean 3.83 -> C1 band

    def test_adaptive_band(self):
        hist = [{"module": "daily_conversation", "scores": {"a": 4.5}, "self_rating": "right"}] * 3
        self.assertEqual(adaptive.evaluate_band(hist, 3)[0], 4)
        hist = [{"module": "daily_conversation", "scores": {"a": 3}, "self_rating": "too_hard"}] * 3
        self.assertEqual(adaptive.evaluate_band(hist, 3)[0], 2)
        self.assertEqual(adaptive.evaluate_band(hist[:2], 3)[0], 3)

    def test_plan_requires_placement(self):
        self.assertEqual(adaptive.plan()["blocks"][0]["module"], "placement")

    def test_redaction(self):
        out = redact("Email john@acme.com, budget $25,000, key shpat_abcdef123456", ["Acme Corp"])
        for s in ("john@", "25,000", "shpat_"):
            self.assertNotIn(s, out)
        self.assertIn("[REDACTED]", redact("Meeting with Acme Corp", ["Acme Corp"]))

    def test_report_empty_period_is_honest(self):
        md = reports.report("weekly")
        self.assertIn("No sessions recorded", md)


if __name__ == "__main__":
    unittest.main()
