import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name("citation_audit.py")
EXAMPLE = SCRIPT.parent.parent / "assets" / "citations.synthetic.json"
if str(SCRIPT.parent) not in sys.path:
    sys.path.insert(0, str(SCRIPT.parent))

import citation_audit as audit


class CitationAuditTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.runs = self.data["runs"]

    def test_distinguishes_citation_claim_support_and_recommendation(self):
        self.runs[0]["citations"].append(dict(self.runs[0]["citations"][0]))
        report = audit.summarize(self.data)
        self.assertEqual(report["interpretation"], "demo_only")
        first, second, last = report["groups"]
        self.assertEqual(first["answered"], 2)
        self.assertEqual(first["answers"]["mentioned"]["count"], 2)
        for metric in ("supported", "unsupported", "recommended", "cited"):
            self.assertEqual(first["answers"][metric], {"count": 1, "rate": 0.5})
        self.assertEqual(second["answers"]["unverified"]["count"], 1)
        self.assertEqual(second["answers"]["mentioned"]["count"], 0)
        self.assertEqual(last["skipped"], 1)
        self.assertIsNone(last["answers"]["cited"]["rate"])

    def test_failures_never_enter_answer_denominator(self):
        self.runs.append(dict(self.runs[-1], id="error", engine="ChatGPT Search", status="failed"))
        first = audit.summarize(self.data)["groups"][0]
        self.assertEqual(first["failed"], 1)
        self.assertEqual(first["answers"]["cited"]["rate"], 0.5)

    def test_review_points_back_to_exact_claim_even_on_a_repeated_url(self):
        self.runs[0]["citations"].reverse()
        report = audit.summarize(self.data)
        self.assertEqual(report["review"], [
            {"run_id": "answer-a", "citation_index": 1, "brand": "recommended", "support": "unsupported"},
            {"run_id": "answer-c", "citation_index": 0, "brand": "absent", "support": "unverified"},
        ])
        self.assertNotIn(self.runs[0]["citations"][1]["evidence"], json.dumps(report))

    def test_locale_and_prompt_are_separate_groups(self):
        self.runs.append(dict(self.runs[1], id="english", locale="en-US"))
        self.runs.append(dict(self.runs[1], id="shortlist", prompt="Which one is fastest?"))
        self.assertEqual(len(audit.summarize(self.data)["groups"]), 5)

    def test_rejects_incompatible_or_untraceable_records(self):
        for changes in ({"id": "answer-b"}, {"brand": "unknown"}, {"status": "skipped"},
                        {"citations": [{"support": "supported"}]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                runs = [dict(self.runs[0], **changes), self.runs[1]]
                audit.summarize(dict(self.data, runs=runs))

    def test_checks_source_host_and_evidence(self):
        citation = self.runs[0]["citations"][0]
        for url in ("https://atlas.example.other.test", "https://atlas.example@other.test",
                    "https://other.test@atlas.example", "file:///tmp/page"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                audit.check_citation(dict(citation, url=url), self.data["hosts"], "source")
        with self.assertRaises(ValueError):
            audit.check_citation(dict(citation, evidence=" "), self.data["hosts"], "source")

    def test_cli_rejects_duplicate_keys_and_accepts_utf8_bom(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "answer log.json"
            for content, code in [(EXAMPLE.read_text(encoding="utf-8"), 0), ('{"a":0,"a":1}', 2)]:
                before = content.encode("utf-8-sig")
                path.write_bytes(before)
                result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(path)], capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertEqual(path.read_bytes(), before)
                report = json.loads(result.stdout)
                if code == 2:
                    self.assertIn("duplicate", report["error"])


if __name__ == "__main__":
    unittest.main()
