"""A project scan must not silently miss the user's files or their changes."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skill" / "p2j" / "scripts"))

import context_registry  # noqa: E402
from inventory import inventory  # noqa: E402


class InventoryRootTests(unittest.TestCase):
    def test_a_skipped_name_above_the_project_does_not_hide_its_files(self) -> None:
        for parent in ("build", "dist", "venv"):
            with self.subTest(parent=parent), tempfile.TemporaryDirectory() as name:
                project = Path(name) / parent / "project"
                project.mkdir(parents=True)
                (project / "README.md").write_text("# Project\n", encoding="utf-8")
                self.assertEqual(
                    [item["path"] for item in inventory(project)["files"]],
                    ["README.md"],
                )

    def test_a_skipped_directory_inside_the_project_stays_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            project = Path(name)
            (project / "node_modules").mkdir()
            (project / "node_modules" / "dep.js").write_text("x", encoding="utf-8")
            (project / "README.md").write_text("# Project\n", encoding="utf-8")
            self.assertEqual(
                [item["path"] for item in inventory(project)["files"]],
                ["README.md"],
            )


class ChangeDetectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name)
        (self.project / "README.md").write_text("# Project\n", encoding="utf-8")

    def snapshot(self) -> dict:
        return context_registry.project_snapshot(
            context_registry.project_identity(self.project)
        )

    def changed_paths_after(self, name: str) -> list[str]:
        path = self.project / name
        path.write_bytes(b"first version")
        before = self.snapshot()
        path.write_bytes(b"second version, different result")
        return context_registry.artifact_changes(before, self.snapshot())["changed"]

    def test_an_edited_artifact_of_any_type_is_reported_as_changed(self) -> None:
        for name in ("churn.ipynb", "deck.pdf", "notes.docx", "main.go"):
            with self.subTest(name=name):
                self.assertEqual(self.changed_paths_after(name), [name])

    def test_desktop_metadata_and_secret_files_are_not_tracked(self) -> None:
        for name in (".DS_Store", ".env", ".env.local", "server.pem", "id_rsa"):
            with self.subTest(name=name):
                self.assertEqual(self.changed_paths_after(name), [])

    def test_generated_cache_directories_are_not_tracked(self) -> None:
        for directory in (".pytest_cache", ".ipynb_checkpoints", ".mypy_cache"):
            with self.subTest(directory=directory):
                (self.project / directory).mkdir()
                self.assertEqual(self.changed_paths_after(f"{directory}/state"), [])

    def test_a_committed_env_template_is_tracked(self) -> None:
        self.assertEqual(self.changed_paths_after(".env.example"), [".env.example"])


if __name__ == "__main__":
    unittest.main()
