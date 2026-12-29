"""Offline Python behavior only. These tests do not import a real GenLayer SDK."""

import json
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
demo = runpy.run_path(str(ROOT / "examples" / "replay.py"))
LocalReplay = demo["LocalReplay"]
Rejected = demo["Rejected"]
casebook = json.loads(demo["FIXTURE"].read_text(encoding="utf-8"))
URL = casebook["source_url"]
TEXT = casebook["source_text"]
GOOD = casebook["cards"][0]
CLAIM = GOOD["claim"]


class EvidenceReplayTests(unittest.TestCase):
    def setUp(self):
        self.local = LocalReplay(URL, TEXT)
        self.local.reply = json.dumps(GOOD["reply"])
        self.card = self.local.card

    def test_three_distinct_cases_and_full_public_view(self):
        expected = {
            "hours": "SUPPORTED",
            "admission": "INSUFFICIENT",
            "closing": "CONTRADICTED",
        }
        for case in casebook["cards"]:
            name = case["card_id"]
            self.local.reply = json.dumps(case["reply"])
            self.card.assess_claim(name, case["claim"], URL)
            result = self.card.get_assessment("reader", name)
            self.assertEqual(result["verdict"], expected[name])
            self.assertEqual(result, {
                "card_id": name, "source_url": URL, "claim": case["claim"],
                "verdict": expected[name], "rationale": case["reply"]["rationale"],
            })
        projected = {
            case["card_id"]: {
                "claim": case["claim"],
                "source_url": URL,
                "verdict": expected[case["card_id"]],
                "rationale": case["reply"]["rationale"],
            }
            for case in casebook["cards"]
        }
        self.assertEqual(self.card.get_my_assessments(), projected)
        self.assertEqual(demo["replay"](), projected)

    def test_prompt_receives_exact_claim_and_synthetic_text(self):
        self.card.assess_claim("a", CLAIM, URL)
        self.assertEqual(self.local.inputs, [f"CLAIM:\n{CLAIM}\n\nSOURCE:\n{TEXT}"])

    def test_json_in_a_markdown_fence(self):
        self.local.reply = "```json\n" + self.local.reply + "\n```"
        self.card.assess_claim("a", CLAIM, URL)
        self.assertEqual(self.card.get_my_assessments()["a"]["verdict"], "SUPPORTED")

    def test_invalid_card_skips_model(self):
        for args in [("", CLAIM, URL), ("a", "", URL), ("a", CLAIM, "http://room.invalid/")]:
            with self.subTest(args=args), self.assertRaisesRegex(Rejected, "Invalid evidence card"):
                self.card.assess_claim(*args)
        self.assertEqual(self.local.inputs, [])
        self.assertEqual(self.card.get_my_assessments(), {})

    def test_duplicate_never_overwrites_or_calls_again(self):
        self.card.assess_claim("one", CLAIM, URL)
        with self.assertRaisesRegex(Rejected, "already exists"):
            self.card.assess_claim("one", "Another claim.", URL)
        self.assertEqual(len(self.local.inputs), 1)
        self.assertEqual(self.card.get_my_assessments()["one"]["claim"], CLAIM)

    def test_owners_can_share_ids_and_lookup_is_public(self):
        self.card.assess_claim("shared", CLAIM, URL)
        self.local.message.sender_address = "other-reader"
        self.assertEqual(self.card.get_my_assessments(), {})
        different = casebook["cards"][1]
        self.local.reply = json.dumps(different["reply"])
        self.card.assess_claim("shared", different["claim"], URL)
        self.assertEqual(self.card.get_my_assessments()["shared"]["verdict"], "INSUFFICIENT")
        self.assertEqual(self.card.get_assessment("reader", "shared")["claim"], CLAIM)

    def test_verdict_and_rationale_errors_do_not_insert_a_card(self):
        for reply, error in [
            ({"verdict": "MAYBE", "rationale": "Unclear."}, "Invalid verdict"),
            ({"rationale": "Unclear."}, "Invalid verdict"),
            ({"verdict": "SUPPORTED"}, "Missing rationale"),
            ({"verdict": "SUPPORTED", "rationale": ""}, "Missing rationale"),
        ]:
            with self.subTest(reply=reply), self.assertRaisesRegex(Rejected, error):
                self.local.reply = json.dumps(reply)
                self.card.assess_claim("unwritten", CLAIM, URL)
            self.assertEqual(self.card.get_my_assessments(), {})

    def test_missing_object_and_broken_json_are_distinct(self):
        self.local.reply = "No JSON here."
        with self.assertRaisesRegex(Rejected, "Invalid assessment JSON"):
            self.card.assess_claim("a", CLAIM, URL)
        self.local.reply = '{"verdict": }'
        with self.assertRaises(json.JSONDecodeError):
            self.card.assess_claim("b", CLAIM, URL)
        self.assertEqual(self.card.get_my_assessments(), {})

    def test_unlisted_https_source_never_leaves_the_fixture(self):
        with self.assertRaisesRegex(AssertionError, "synthetic source"):
            self.card.assess_claim("a", CLAIM, "https://another.invalid/")
        self.assertEqual(self.card.get_my_assessments(), {})

    def test_replay_restores_imports_and_has_no_socket_dependency(self):
        before = sys.modules.get("genlayer")
        with patch("socket.socket", side_effect=AssertionError("Unexpected socket")), \
             patch("socket.getaddrinfo", side_effect=AssertionError("Unexpected DNS")):
            first = demo["replay"]()
            self.assertEqual(first, demo["replay"]())
        self.assertIs(sys.modules.get("genlayer"), before)


if __name__ == "__main__":
    unittest.main()
