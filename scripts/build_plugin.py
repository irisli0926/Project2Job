"""Build the installable Project2Job plugin from the repository source.

`plugins/project2job/` is generated and committed: Claude Code and Codex install
a plugin by copying that one folder, so everything it needs must be inside it.
Edit `skill/`, `schemas/`, or `src/`, then run `make plugin`.
"""

from __future__ import annotations

import argparse
import filecmp
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skill" / "p2j" / "scripts"))

from install_suite import install_suite  # noqa: E402

PLUGIN = ROOT / "plugins" / "project2job"
METADATA = {
    "name": "project2job",
    "version": "0.1.0",
    "description": (
        "Turn one real AI project and one target job description into claims, "
        "resume bullets, and interview answers you can defend with evidence."
    ),
    "author": {"name": "Iris", "url": "https://irisli.dev"},
    "homepage": "https://irisli.dev/work/project2job/",
    "repository": "https://github.com/irisli0926/Project2Job",
    "license": "MIT",
    "keywords": [
        "ai-product-management",
        "career",
        "evidence",
        "interview-preparation",
        "portfolio",
        "resume",
    ],
}
OPENAI_INTERFACE = {
    "displayName": "Project2Job",
    "shortDescription": "Interview claims your project can back up.",
    "longDescription": METADATA["description"],
    "developerName": "Iris",
    "category": "Productivity",
    "websiteURL": METADATA["homepage"],
    "defaultPrompt": [
        "Use Project2Job to judge my project against this job description.",
    ],
}
README = """# Project2Job

{description}

Give it one job description and one local project folder, then ask for what you
need: a verdict on the project, an evidence audit, company research, one
interview answer, a mock interview, or the next thing to build.

Install in Claude Code:

    /plugin install project2job --marketplace irisli0926/Project2Job

Install in Codex:

    codex plugin marketplace add irisli0926/Project2Job
    codex plugin add project2job@project2job

What to expect:

- Everything runs in your own agent. The bundled scripts need Python 3.9 or
  later and install nothing.
- Your project files are read, never changed. Saved context stays in
  `~/.project2job` and is written only after you agree.
- An exported claim needs a verbatim quote from your project, and its numbers
  must appear in that quote. The check does not judge meaning, so read each
  claim against its quote.

This is an early release. It has not been shown to beat a strong prompt or to
improve hiring outcomes.

Source, install steps, and evaluation: {repository}
"""


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def build_plugin(destination: Path) -> Path:
    install_suite(destination / "skills")
    write_json(
        destination / "plugin.json",
        {
            "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            **METADATA,
            "extensions": {"com.openai": {"interface": OPENAI_INTERFACE}},
        },
    )
    write_json(
        destination / ".claude-plugin" / "plugin.json",
        {**METADATA, "displayName": "Project2Job"},
    )
    (destination / "README.md").write_text(README.format(**METADATA), encoding="utf-8")
    shutil.copyfile(ROOT / "LICENSE", destination / "LICENSE")
    return destination


def plugin_files(root: Path) -> set[str]:
    return {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
        and "__pycache__" not in path.parts
        and path.name != ".DS_Store"
    }


def differences(built: Path, committed: Path) -> list[str]:
    """Files that are missing, extra, or changed between two plugin folders."""
    left, right = plugin_files(built), plugin_files(committed)
    changed = {
        name
        for name in left & right
        if not filecmp.cmp(built / name, committed / name, shallow=False)
    }
    return sorted((left ^ right) | changed)


def write_archive(plugin: Path, archive: Path) -> None:
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for name in sorted(plugin_files(plugin)):
            # A fixed timestamp keeps the archive identical between builds.
            entry = zipfile.ZipInfo(f"{METADATA['name']}/{name}")
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            bundle.writestr(entry, (plugin / name).read_bytes())


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the Project2Job plugin.")
    parser.add_argument(
        "--check", action="store_true", help="Fail if the committed plugin is stale."
    )
    parser.add_argument("--archive", type=Path, help="Write a zip instead.")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temporary:
        built = build_plugin(Path(temporary) / METADATA["name"])
        if args.archive:
            write_archive(built, args.archive)
            print(f"Built {args.archive}")
            return
        stale = differences(built, PLUGIN) if PLUGIN.is_dir() else ["(not built)"]
        if args.check:
            if stale:
                raise SystemExit(
                    "The committed plugin is stale; run `make plugin`:\n"
                    + "\n".join(stale)
                )
            print("The committed plugin matches its source.")
            return
        if PLUGIN.is_dir():
            shutil.rmtree(PLUGIN)
        shutil.copytree(built, PLUGIN)
        print(f"Built {PLUGIN.relative_to(ROOT)} ({len(stale)} files changed)")


if __name__ == "__main__":
    main()
