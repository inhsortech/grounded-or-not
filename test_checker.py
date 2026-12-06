import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from checker import EXAMPLES, POLICY, check_claims


class CheckerTests(unittest.TestCase):
    def test_examples(self):
        source = "Returns are accepted within 30 days of delivery."
        expected = {
            "supported": [(EXAMPLES["supported"], "supported", source)],
            "unsupported": [(EXAMPLES["unsupported"], "unsupported", None)],
            "mixed": [(source[:-1], "supported", source),
                      ("return shipping is free.", "unsupported", None)],
        }
        for name, rows in expected.items():
            with self.subTest(case=name):
                self.assertEqual(check_claims(POLICY, EXAMPLES[name]), [
                    dict(claim=claim, verdict=verdict, evidence=evidence)
                    for claim, verdict, evidence in rows
                ])

    def test_return_window_pairs(self):
        policy = "Returns are accepted within 30 days of delivery."
        paraphrase = "Customers have 30 days after delivery to make a return."
        cases = [
            (policy, paraphrase, True),
            (paraphrase, policy, True),
            (policy, "You have thirty days after delivery to make a return.", True),
            ("Returns are accepted within 14 days of purchase.",
             "You have 14 days after purchase to make a return.", True),
            (policy, "Returns are accepted within a month of delivery.", False),
            (policy, "Customers have 31 days after delivery to make a return.", False),
            (policy, "Customers have 30 days after purchase to make a return.", False),
            (policy, "Customers have 30 business days after delivery to make a return.", False),
            (policy, "Customers do not have 30 days after delivery to make a return.", False),
            ("Returns are accepted within 30 days of delivery for unopened items.", paraphrase, False),
        ]
        for reference, answer, supported in cases:
            with self.subTest(reference=reference, answer=answer):
                self.assertEqual(check_claims(reference, answer), [dict(
                    claim=answer, verdict="supported" if supported else "unsupported",
                    evidence=reference if supported else None,
                )])

    def test_file_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            policy = Path(directory, "policy.txt")
            answer = Path(directory, "answer.txt")
            policy.write_text("Shipping costs $1.50.", encoding="utf-8")
            answer.write_text("Shipping costs $1.50; shipping costs $150.", encoding="utf-8")
            run = subprocess.run(
                [sys.executable, Path(__file__).with_name("checker.py"), policy, answer],
                capture_output=True, text=True, check=True,
            )
        self.assertEqual(json.loads(run.stdout), [
            dict(claim="Shipping costs $1.50", verdict="supported", evidence="Shipping costs $1.50."),
            dict(claim="shipping costs $150.", verdict="unsupported", evidence=None),
        ])
