"""The published plugin must match its source and run with nothing else present."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "project2job"
sys.path.insert(0, str(ROOT))

from scripts.build_plugin import build_plugin, differences  # noqa: E402


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class SourceParityTests(unittest.TestCase):
    def test_the_committed_plugin_matches_its_source(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            built = build_plugin(Path(name) / "project2job")
            self.assertEqual(
                differences(built, PLUGIN), [], "run `make plugin` and commit the result"
            )

    def test_drift_is_reported_by_file(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            built = build_plugin(Path(name) / "project2job")
            (built / "skills" / "p2j" / "SKILL.md").write_text("edited", encoding="utf-8")
            (built / "LICENSE").unlink()
            (built / "extra.txt").write_text("x", encoding="utf-8")
            self.assertEqual(
                differences(built, PLUGIN),
                ["LICENSE", "extra.txt", "skills/p2j/SKILL.md"],
            )


class ManifestTests(unittest.TestCase):
    def test_every_manifest_names_the_same_plugin_and_version(self) -> None:
        portable = load(PLUGIN / "plugin.json")
        claude = load(PLUGIN / ".claude-plugin" / "plugin.json")
        for key in ("name", "version", "description", "license", "repository"):
            self.assertEqual(portable[key], claude[key], key)
        version = portable["version"]
        project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn(f'version = "{version}"', project)
        self.assertIn(
            f"## {version}", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        )

    def test_both_marketplaces_point_at_the_plugin(self) -> None:
        name = load(PLUGIN / "plugin.json")["name"]
        claude = load(ROOT / ".claude-plugin" / "marketplace.json")
        codex = load(ROOT / ".agents" / "plugins" / "marketplace.json")
        self.assertEqual(claude["name"], codex["name"])
        for source in (
            claude["plugins"][0]["source"],
            codex["plugins"][0]["source"]["path"],
        ):
            self.assertTrue(source.startswith("./"))
            self.assertEqual((ROOT / source).resolve(), PLUGIN)
        self.assertEqual(claude["plugins"][0]["name"], name)
        self.assertEqual(codex["plugins"][0]["name"], name)


class StandaloneTests(unittest.TestCase):
    """Run a copy of the plugin away from the repository and from site-packages."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.plugin = self.root / "cache" / "project2job"
        shutil.copytree(PLUGIN, self.plugin)
        self.work = self.root / "work"
        self.work.mkdir()
        (self.work / "README.md").write_text(
            "# Agent\n\nThe evaluation ran on 20 labeled cases.\n", encoding="utf-8"
        )
        (self.work / "jd.txt").write_text("AI Product Manager\n", encoding="utf-8")

    def run_script(self, script: str, *arguments: str) -> tuple[int, dict]:
        environment = {
            **os.environ,
            "P2J_HOME": str(self.root / "home"),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        environment.pop("PYTHONPATH", None)
        completed = subprocess.run(
            [
                sys.executable,
                "-S",  # no site-packages: the plugin may not need an install step
                str(self.plugin / "skills" / "p2j" / "scripts" / script),
                *arguments,
            ],
            cwd=self.work,
            capture_output=True,
            text=True,
            env=environment,
        )
        self.assertTrue(completed.stdout, completed.stderr)
        return completed.returncode, json.loads(completed.stdout)

    def test_inventory_runs(self) -> None:
        code, report = self.run_script("inventory.py", ".", "--summary")
        self.assertEqual((code, report["file_count"]), (0, 2))

    def test_a_claim_is_checked_against_its_source(self) -> None:
        claim = {
            "text": "Ran an evaluation on 20 labeled cases.",
            "source_refs": [
                {
                    "source_id": "README.md",
                    "location": "README.md:3",
                    "quote": "The evaluation ran on 20 labeled cases.",
                }
            ],
        }
        for text, expected in ((claim["text"], 0), ("Ran 500 cases.", 1)):
            path = self.root / "claim.json"
            path.write_text(json.dumps({**claim, "text": text}), encoding="utf-8")
            code, _ = self.run_script(
                "claim_support.py", str(path), "--source", "README.md"
            )
            self.assertEqual(code, expected, text)

    def test_a_pack_is_checked_against_the_bundled_schema(self) -> None:
        recorded = ROOT / "lab" / "day5" / "outputs" / "skill" / "S05.json"
        code, report = self.run_script(
            "validate_output.py", str(recorded), "--schema", "application_pack"
        )
        self.assertEqual((code, report["valid"]), (0, True))

    def test_the_agent_runtime_loads(self) -> None:
        code, report = self.run_script(
            "stateful_agent.py", "--project", ".", "--jd-file", "jd.txt"
        )
        self.assertEqual(
            (code, report["result"]["stop_reason"]), (0, "analysis_required")
        )

    def test_every_file_a_skill_points_to_is_in_the_plugin(self) -> None:
        for skill in sorted((self.plugin / "skills").iterdir()):
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            paths = re.findall(r"(?:\.\./p2j/)?(?:references|scripts)/[\w./-]+\.\w+", text)
            for relative in paths:
                with self.subTest(skill=skill.name, path=relative):
                    self.assertTrue((skill / relative).is_file())


class ArchiveTests(unittest.TestCase):
    def test_the_archive_holds_one_plugin_folder_and_is_reproducible(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            archives = [Path(name) / "a.zip", Path(name) / "b.zip"]
            for archive in archives:
                subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "scripts" / "build_plugin.py"),
                        "--archive",
                        str(archive),
                    ],
                    check=True,
                    capture_output=True,
                )
            with zipfile.ZipFile(archives[0]) as bundle:
                names = set(bundle.namelist())
            self.assertIn("project2job/plugin.json", names)
            self.assertIn("project2job/skills/p2j/SKILL.md", names)
            self.assertEqual({item.split("/")[0] for item in names}, {"project2job"})
            self.assertEqual(archives[0].read_bytes(), archives[1].read_bytes())


if __name__ == "__main__":
    unittest.main()
