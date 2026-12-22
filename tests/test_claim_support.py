"""A citation that resolves is not proof that the source says the claim.

An audit rewrote one Project Highlight to "50,000 weekly active users ... 40%",
left its valid citation alone, and the export gate reported `valid: true`.
"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skill" / "p2j" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from claim_support import check_claims, unsupported_numbers  # noqa: E402

try:
    import jsonschema  # noqa: F401

    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

FIXTURE = ROOT / "lab" / "fixtures" / "fixture_project_with_code_no_users.md"
RECORDED = ROOT / "lab" / "day5" / "outputs" / "skill" / "S05.json"
QUOTE = "The repository contains an Agent loop, tool registry, and structured output tests."


class NumberTests(unittest.TestCase):
    def test_numbers_missing_from_the_source_are_named(self) -> None:
        for claim, source, missing in (
            ("Reached 50,000 weekly users", "Tested with 5 users", ["50,000"]),
            ("Raised retention 40%", "Ran 40 cases", ["40%"]),
            ("Tested with five users", "Tested with 3 users", ["five"]),
            ("Doubled activation", "Activation improved", ["Doubled"]),
            ("服务 5万 用户", "服务 500 用户", ["5万"]),
        ):
            with self.subTest(claim=claim):
                self.assertEqual(unsupported_numbers(claim, source), missing)

    def test_the_same_number_written_differently_is_supported(self) -> None:
        for claim, source in (
            ("Reached 50,000 users", "50000 users"),
            ("Reached 50k users", "50,000 users"),
            ("Tested with five users", "Tested with 5 users"),
            ("Tested twenty-five cases", "Ran 25 cases"),
            ("Accuracy rose to 90 percent", "accuracy: 90%"),
            ("服务 5万 用户", "50,000 users"),
            ("Built a GPT-4 workflow", "Uses GPT-4"),
            ("Designed the evaluation plan", "Evaluation plan"),
        ):
            with self.subTest(claim=claim):
                self.assertEqual(unsupported_numbers(claim, source), [])


class ClaimSupportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.sources = {"project.md": FIXTURE}

    def check(self, text: str, quote: str | None = QUOTE, location: str = "project.md:3"):
        ref = {"source_id": "project.md", "location": location}
        if quote is not None:
            ref["quote"] = quote
        return check_claims({"text": text, "source_refs": [ref]}, self.sources)

    def test_a_quoted_claim_passes_and_is_paired_for_review(self) -> None:
        report = self.check("Built an Agent loop with a tool registry.")
        self.assertTrue(report["all_supported"], report)
        self.assertEqual(report["semantic_review"], "required")
        self.assertEqual(report["claims"][0]["quotes"], [QUOTE])

    def test_an_invented_metric_behind_a_real_citation_fails(self) -> None:
        report = self.check("Grew to 50,000 weekly users and raised retention 40%.")
        self.assertFalse(report["all_supported"])
        self.assertEqual(
            report["claims"][0]["problems"],
            [{"code": "number_not_in_quote", "values": ["50,000", "40%"]}],
        )

    def problem_codes(self, report: dict) -> list[str]:
        return [item["code"] for item in report["claims"][0]["problems"]]

    def test_a_citation_without_a_quote_fails(self) -> None:
        self.assertEqual(
            self.problem_codes(self.check("Built an Agent loop.", None)),
            ["quote_missing"],
        )

    def test_a_quote_the_cited_span_does_not_contain_fails(self) -> None:
        for quote, location in (
            ("The product was launched to production.", "project.md:3"),
            (QUOTE, "project.md:4"),
        ):
            with self.subTest(quote=quote):
                self.assertEqual(
                    self.problem_codes(self.check("Launched.", quote, location)),
                    ["quote_not_in_source"],
                )

    def test_a_fragment_too_short_to_judge_fails(self) -> None:
        self.assertEqual(
            self.problem_codes(self.check("Launched to production.", "The")),
            ["quote_too_short"],
        )

    def test_a_short_quote_that_is_the_whole_cited_line_passes(self) -> None:
        self.assertTrue(
            self.check("An AI Agent.", "# AI Agent", "project.md:1")["all_supported"]
        )

    def test_a_quote_may_wrap_across_cited_lines(self) -> None:
        quote = "structured output tests. No user research"
        self.assertTrue(
            self.check("No user research yet.", quote, "project.md:3-4")["all_supported"]
        )

    def test_an_unresolvable_citation_fails(self) -> None:
        self.assertEqual(
            self.problem_codes(self.check("Built it.", QUOTE, "project.md:2")),
            ["citation_unresolved"],
        )

    def test_a_claim_without_any_citation_fails(self) -> None:
        report = check_claims({"text": "Built it.", "source_refs": []}, self.sources)
        self.assertEqual(self.problem_codes(report), ["citation_missing"])

    def test_an_output_with_no_claims_is_not_reported_as_supported(self) -> None:
        self.assertFalse(check_claims({"claims": []}, self.sources)["all_supported"])


def quoted_pack() -> dict:
    """The recorded S05 pack with the source text each citation points at."""
    pack = json.loads(RECORDED.read_text(encoding="utf-8"))
    lines = FIXTURE.read_text(encoding="utf-8").splitlines()

    def walk(node: object) -> None:
        if isinstance(node, dict):
            if "source_id" in node and "location" in node:
                start, _, end = node["location"].rpartition(":")[2].partition("-")
                node["quote"] = "\n".join(lines[int(start) - 1 : int(end or start)])
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(pack)
    return pack


class ApplicationPackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.sources = {"S05_project.md": FIXTURE}

    def failing_pointers(self, pack: dict) -> list[str]:
        return [
            item["pointer"]
            for item in check_claims(pack, self.sources)["claims"]
            if item["problems"]
        ]

    def test_a_quoted_pack_passes(self) -> None:
        self.assertEqual(self.failing_pointers(quoted_pack()), [])

    def test_an_invented_metric_is_caught_in_every_copyable_field(self) -> None:
        invented = " It reached 50,000 weekly users."
        for pointer, edit in (
            ("/project_highlights/0", lambda p: p["project_highlights"][0]),
            ("/interview_pack/intro_30_seconds", lambda p: p["interview_pack"]),
            (
                "/interview_pack/answer_drafts/0/grounded_draft",
                lambda p: p["interview_pack"]["answer_drafts"][0],
            ),
        ):
            with self.subTest(pointer=pointer):
                pack = quoted_pack()
                node = edit(pack)
                key = pointer.rsplit("/", 1)[1]
                key = key if key in node else "text"
                node[key] += invented
                self.assertEqual(self.failing_pointers(pack), [pointer])


class CommandTests(unittest.TestCase):
    def run_script(self, script: str, instance: dict, *extra: str) -> tuple[int, dict]:
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "output.json"
            path.write_text(json.dumps(instance), encoding="utf-8")
            completed = subprocess.run(
                [sys.executable, str(SCRIPTS / script), str(path), *extra],
                capture_output=True,
                text=True,
            )
        return completed.returncode, json.loads(completed.stdout)

    def test_a_single_asset_is_checked_without_a_full_pack(self) -> None:
        asset = {
            "text": "Built an Agent loop.",
            "source_refs": [
                {"source_id": "project.md", "location": "line 3", "quote": QUOTE}
            ],
        }
        source = ("--source", f"project.md={FIXTURE}")
        self.assertEqual(self.run_script("claim_support.py", asset, *source)[0], 0)
        invented = copy.deepcopy(asset)
        invented["text"] = "Reached 50,000 users."
        self.assertEqual(self.run_script("claim_support.py", invented, *source)[0], 1)

    @unittest.skipUnless(HAS_JSONSCHEMA, "jsonschema is optional")
    def test_the_export_gate_rejects_an_invented_metric(self) -> None:
        arguments = (
            "--schema",
            "application_pack",
            "--source",
            f"S05_project.md={FIXTURE}",
        )
        code, report = self.run_script("validate_output.py", quoted_pack(), *arguments)
        self.assertEqual((code, report["export_ready"]), (0, True), report)

        pack = quoted_pack()
        pack["project_highlights"][0]["text"] = "Reached 50,000 weekly users."
        code, report = self.run_script("validate_output.py", pack, *arguments)
        self.assertEqual((code, report["export_ready"]), (1, False))
        self.assertTrue(report["source_resolution"]["all_resolve"])
        self.assertFalse(report["claim_support"]["all_supported"])

    @unittest.skipUnless(HAS_JSONSCHEMA, "jsonschema is optional")
    def test_a_shape_check_without_sources_is_not_export_ready(self) -> None:
        code, report = self.run_script(
            "validate_output.py", quoted_pack(), "--schema", "application_pack"
        )
        self.assertEqual((code, report["valid"], report["export_ready"]), (0, True, False))


if __name__ == "__main__":
    unittest.main()
