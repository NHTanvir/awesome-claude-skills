from __future__ import annotations

import json
import shutil
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILL: dict[str, object] = {
    "slug": "example-org-pdf-forms",
    "name": "pdf-forms",
    "repo": "example-org/pdf-skills",
    "path": "skills/pdf-forms",
    "kind": "skill",
    "category": "documents",
    "blurb": "Fills and checks PDF forms from a field map.",
    "has_scripts": True,
    "license": "Apache-2.0",
}
PACK: dict[str, object] = {
    "slug": "example-org-notes",
    "name": "notes",
    "repo": "example-org/notes",
    "path": "skills",
    "kind": "pack",
    "category": "research",
    "blurb": "Reads and writes plain text notes.",
    "has_scripts": False,
    "license": "MIT",
}


def skill(**overrides: object) -> dict[str, object]:
    return {**SKILL, **overrides}


def pack(**overrides: object) -> dict[str, object]:
    return {**PACK, **overrides}


def skill_md(name: str, description: str = "Does one job. Use when asked.", extra: str = "") -> str:
    return f"---\nname: {name}\ndescription: {description}\n{extra}---\n\n# Steps\n"


def write_entry(repo: Path, data: dict[str, object], stem: str = "") -> Path:
    path = repo / "entries" / f"{stem or data['slug']}.toml"
    path.write_text("".join(f"{k} = {json.dumps(v)}\n" for k, v in data.items()), encoding="utf-8")
    return path


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "data", tmp_path / "data", ignore=shutil.ignore_patterns("health.json"))
    (tmp_path / "entries").mkdir()
    write_entry(tmp_path, SKILL)
    write_entry(tmp_path, PACK)
    return tmp_path


class FakeGitHub:
    """Answers repo, tree and raw URLs from {"owner/name": {"path": content}}."""

    def __init__(self) -> None:
        self.meta: dict[str, dict[str, object]] = {}
        self.files: dict[str, dict[str, str]] = {}
        self.modes: dict[str, str] = {}
        self.status: dict[str, int] = {}

    def add(self, name: str, files: dict[str, str], license_id: str | None = "MIT") -> None:
        self.meta[name] = {
            "full_name": name,
            "archived": False,
            "pushed_at": "2026-12-01T00:00:00Z",
            "license": {"spdx_id": license_id} if license_id else None,
        }
        self.files[name] = files

    def __call__(self, url: str) -> tuple[int, str]:
        for part, status in self.status.items():
            if part in url:
                return status, ""
        if url.startswith("https://raw.githubusercontent.com/"):
            owner, name, _, path = unquote(url).split("/", 6)[3:]
            body = self.files.get(f"{owner}/{name}", {}).get(path)
            return (200, body) if body is not None else (404, "")
        rest = unquote(url).removeprefix("https://api.github.com/repos/")
        name, _, tree = rest.partition("/git/trees/")
        if name not in self.meta:
            return 404, ""
        if not tree:
            return 200, json.dumps(self.meta[name])
        folder = tree.removesuffix("?recursive=1").removeprefix("HEAD").removeprefix(":")
        prefix = f"{folder}/" if folder else ""
        nodes = [
            {"path": p.removeprefix(prefix), "type": "blob", "mode": self.modes.get(p, "100644")}
            for p in self.files[name]
            if p.startswith(prefix)
        ]
        return (200, json.dumps({"tree": nodes, "truncated": False})) if nodes else (404, "")


@pytest.fixture
def github() -> FakeGitHub:
    fake = FakeGitHub()
    fake.add(
        "example-org/pdf-skills",
        {
            "skills/pdf-forms/SKILL.md": skill_md("pdf-forms"),
            "skills/pdf-forms/scripts/fill.py": "print()",
            "README.md": "# PDF",
        },
        "Apache-2.0",
    )
    fake.add(
        "example-org/notes",
        {
            "skills/daily/SKILL.md": skill_md("daily"),
            "skills/weekly/SKILL.md": skill_md("weekly"),
        },
    )
    return fake
