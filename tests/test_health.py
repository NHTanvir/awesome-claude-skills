from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import FakeGitHub, pack, skill, skill_md, write_entry
from health import main
from skillcheck import RateLimitedError

NOW = ["--now", "2026-12-23"]


def states(repo: Path) -> dict[str, Any]:
    data = json.loads((repo / "data" / "health.json").read_text())
    return {slug: info["state"] for slug, info in data["entries"].items()}


def test_healthy_run(repo: Path, github: FakeGitHub, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(NOW, repo, github) == 0
    assert "All entries are healthy (checked 2026-12-23)" in capsys.readouterr().out
    assert states(repo) == {"example-org-notes": "ok", "example-org-pdf-forms": "ok"}


def test_archived_repo_marked(repo: Path, github: FakeGitHub) -> None:
    github.meta["example-org/notes"]["archived"] = True
    assert main(NOW, repo, github) == 1
    assert states(repo)["example-org-notes"] == "archived"


def test_stale_missing_invalid_unparsed_and_unknown(repo: Path, github: FakeGitHub) -> None:
    meta = github.meta["example-org/pdf-skills"]
    files = github.files["example-org/pdf-skills"]
    path = "skills/pdf-forms/SKILL.md"

    def state() -> str:
        main(NOW, repo, github)
        return str(states(repo)["example-org-pdf-forms"])

    meta["pushed_at"] = "2025-12-22T00:00:00Z"
    assert state() == "stale"
    meta["pushed_at"] = "2025-12-23T00:00:00Z"
    assert state() == "ok", "exactly 12 months is not over 12 months"
    files[path] = skill_md("other-name")
    assert state() == "invalid"
    files[path] = skill_md("pdf-forms", "Use when: asked")
    assert state() == "unparsed"
    del files[path]
    assert state() == "missing"
    github.status = {"pdf-skills/git/trees": 0}
    assert state() == "unknown"


def test_rate_limit_exits_3_without_marking(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    def limited(url: str) -> tuple[int, str]:
        raise RateLimitedError(url)

    assert main(NOW, repo, limited) == 3
    assert "nothing was marked" in capsys.readouterr().err
    assert not (repo / "data" / "health.json").exists()


def test_report_names_drift(repo: Path, github: FakeGitHub) -> None:
    write_entry(repo, skill(has_scripts=False, license="MIT"))
    write_entry(repo, pack(license="none"))
    github.meta["example-org/pdf-skills"]["full_name"] = "example-org/renamed"
    github.files["example-org/notes"]["skills/extra/SKILL.md"] = "no frontmatter"
    github.files["example-org/notes"]["skills/LICENSE.txt"] = "MIT"
    report = repo / "report.md"
    assert main([*NOW, "--report", str(report)], repo, github) == 1
    text = report.read_text()
    assert "set has_scripts = true" in text
    assert "says MIT, GitHub says Apache-2.0" in text
    assert 'set repo = "example-org/renamed"' in text
    assert "ok: entries/example-org-notes.toml (2 of 3 valid;" in text
    assert "entries/example-org-notes.toml says none" in text
