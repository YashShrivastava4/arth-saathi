"""Offline regression checks for configuration, agents and optional runtimes."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

import agents
import guardrails
import rag
import voice
from tools import compute_emi


class LoanAgentTests(unittest.TestCase):
    def test_explicit_rate_and_tenure_are_used(self):
        with patch.object(agents, "find_facts", return_value=[]):
            draft = agents.advisor_agent("EMI for 2 years at 10% for a 50,000 loan", {}, "en")
        expected = compute_emi(5000000, 1000, 24)
        self.assertIn(expected["emi_paise"], draft["computed_numbers"])
        self.assertIn("10% annually over 24 months", draft["reply"])

    def test_loan_amounts_and_defaults(self):
        self.assertEqual(agents._parse_principal("₹1.5 lakh loan"), 15000000)
        self.assertEqual(agents._parse_principal("Rs. 500 loan for 2 months at 0%"), 50000)
        with patch.object(agents, "find_facts", return_value=[]):
            draft = agents.advisor_agent("calculate EMI", {}, "en")
        self.assertIn("sample annual rate", draft["reply"])
        self.assertIn("sample tenure", draft["reply"])

    def test_invalid_terms_and_risky_claims(self):
        with patch.object(agents, "find_facts", return_value=[]):
            invalid = agents.advisor_agent("loan of 50000 at -5% for 12 months", {}, "en")
            risky = agents.advisor_agent("guaranteed double returns", {}, "en")
        self.assertEqual(invalid["tool_calls"], [])
        self.assertIn("caution", risky["reply"])
        self.assertNotIn("₹9,99,999", risky["reply"])
        self.assertEqual(agents.critic(risky["reply"], [])["status"], "delivered")

    def test_critic_rejects_unverified_decimal_amount(self):
        self.assertEqual(agents.critic("Your EMI is ₹50.99", [5000])["status"], "refused")


class OptionalRuntimeTests(unittest.TestCase):
    def test_failed_embedding_does_not_delete_existing_index(self):
        from unittest.mock import Mock
        client = Mock()
        with tempfile.TemporaryDirectory() as parent:
            Path(parent, "guide.txt").write_text("A sample financial learning document. " * 4)
            with patch.object(rag, "DOCS_DIR", parent), \
                 patch.object(rag, "_client", return_value=client), \
                 patch.object(rag, "_embed", side_effect=ConnectionError("offline")):
                with self.assertRaises(ConnectionError):
                    rag.build_index()
            client.delete_collection.assert_not_called()

    def test_chunking_invalid_overlap_fails_instead_of_looping(self):
        for size, overlap in ((0, 0), (5, 5), (5, -1)):
            with self.assertRaises(ValueError):
                rag._chunk_text("sample", size, overlap)

    def test_missing_collection_is_not_cached(self):
        class FakeClient:
            def __init__(self):
                self.calls = 0

            def get_collection(self, name):
                self.calls += 1
                if self.calls == 1:
                    raise ValueError("not built yet")
                return "ready"

        with patch.object(rag, "_COLS", {}), patch.object(rag, "_client", return_value=FakeClient()):
            self.assertIsNone(rag._collection("test"))
            self.assertEqual(rag._collection("test"), "ready")

    def test_failed_synthesis_removes_temporary_audio(self):
        class BrokenVoice:
            def synthesize_wav(self, text, file):
                raise RuntimeError("simulated synthesis failure")

        with tempfile.TemporaryDirectory() as parent:
            target = str(Path(parent) / "tts")
            Path(target).mkdir()
            with patch.object(voice, "_get_tts", return_value=BrokenVoice()), \
                 patch.object(voice.tempfile, "mkdtemp", return_value=target):
                self.assertIn("error", voice.synthesize("hello"))
            self.assertFalse(Path(target).exists())

    def test_distress_message_does_not_claim_live_handoff(self):
        verdict = guardrails.inspect_input("I want to kill myself", "en")
        self.assertEqual(verdict["status"], "escalated")
        self.assertIn("cannot contact", verdict["reply"])
        self.assertNotIn("9152987821", verdict["reply"])


if __name__ == "__main__":
    unittest.main()
