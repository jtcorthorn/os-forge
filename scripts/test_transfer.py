"""Exercise the handoff scorer on invented, local examples."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check_transfer import example, score, unique_object


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.key, self.answers = example()

    def test_latest_draft_does_not_override_approval(self):
        result = score(self.key, self.answers)
        self.assertEqual(result["status"], "different")
        self.assertEqual(result["mismatched_fields"],
                         {"replay": [], "transfer": [], "exception": ["decision", "source"]})

    def test_order_is_irrelevant_but_open_work_matters(self):
        self.answers[2].update(decision="east", source="S1")
        self.assertEqual(score(self.key, self.answers[::-1])["status"], "match")
        self.answers[1]["pending"] = "none"
        self.assertEqual(score(self.key, self.answers)["mismatched_fields"]["transfer"], ["pending"])

    def test_case_and_kind_coverage(self):
        for rows in (self.answers[:2], self.answers + self.answers[:1],
                     [*self.answers[:2], self.answers[0]],
                     [*self.answers[:2], dict(self.answers[2], case="D")]):
            with self.assertRaises(ValueError):
                score(self.key, rows)
        self.key[2]["kind"] = "transfer"
        with self.assertRaises(ValueError):
            score(self.key, self.answers)

    def test_malformed_or_ambiguous_fields(self):
        for value in ("", " ", "west ", 1, [], None):
            self.answers[0]["decision"] = value
            with self.assertRaises(ValueError):
                score(self.key, self.answers)
        with self.assertRaises(ValueError):
            json.loads('{"case":"A","case":"B"}', object_pairs_hook=unique_object)

    def test_cli_results(self):
        script = Path(__file__).with_name("check_transfer.py")
        def run(*args):
            proc = subprocess.run([sys.executable, "-B", str(script), *args],
                                  capture_output=True, text=True, timeout=20)
            return proc.returncode, json.loads(proc.stdout)
        code, demo = run("--demo")
        self.assertEqual((code, demo["corrected"]["status"]), (0, "match"))
        with tempfile.TemporaryDirectory() as folder:
            key, answers = Path(folder)/"key.json", Path(folder)/"answers.json"
            key.write_text(json.dumps(self.key), encoding="utf-8")
            for other in (answers, key):
                self.assertEqual(run("--key", key, "--answers", other)[0], 2)
            answers.write_text(json.dumps(self.answers), encoding="utf-8")
            self.assertEqual(run("--key", key, "--answers", answers)[0], 1)
            self.answers[2].update(decision="east", source="S1")
            answers.write_text(json.dumps(self.answers), encoding="utf-8")
            self.assertEqual(run("--key", key, "--answers", answers)[0], 0)
