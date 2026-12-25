from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from conftest import skill, write_entry
from pr_check import changed_files, check_pr, main

NEW = skill(slug="new-skill", name="new-skill", repo="example-org/new", path="skills/new-skill")


def test_valid_one_file_pr_passes(repo: Path) -> None:
    write_entry(repo, NEW)
    assert check_pr([("A", "entries/new-skill.toml")], repo) == []


@pytest.mark.parametrize(
    "path",
    [
        "README.md",
        "skills.json",
        "data/health.json",
        "docs/categories/documents.md",
        "docs/skills-with-scripts.md",
    ],
)
def test_pr_touching_generated_file_fails(repo: Path, path: str) -> None:
    write_entry(repo, NEW)
    problems = check_pr([("A", "entries/new-skill.toml"), ("M", path)], repo)
    assert len(problems) == 1 and problems[0].startswith(f"{path} is generated after merge")


def test_hand_written_guide_is_not_generated(repo: Path) -> None:
    assert check_pr([("M", "docs/skill-or-plugin.md")], repo) == []


def test_pr_with_two_entry_files_fails(repo: Path) -> None:
    changes = [("M", "entries/example-org-pdf-forms.toml"), ("M", "entries/example-org-notes.toml")]
    problems = check_pr(changes, repo)
    assert len(problems) == 1 and problems[0].startswith("one entry per PR; this PR changes 2")


def test_entry_and_code_together_fail(repo: Path) -> None:
    changes = [("M", "entries/example-org-notes.toml"), ("M", "scripts/render.py")]
    assert "also changed: scripts/render.py" in check_pr(changes, repo)[0]


def _git(repo: Path, *args: str) -> None:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run(["git", *identity, *args], cwd=repo, check=True, capture_output=True)


def test_main_against_git_base(repo: Path) -> None:
    _git(repo, "init", "-b", "develop")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-m", "base")
    _git(repo, "checkout", "-b", "pr")
    write_entry(repo, NEW)
    write_entry(repo, NEW, "a\nb")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-m", "add")
    assert len(changed_files("develop", repo)) == 2
    assert main(["--base", "develop"], repo) == 1
    out = repo / "outputs"
    assert main(["--base", "develop", "--outputs", str(out)], repo) == 0
    assert out.read_text() == "code=false\nentries=entries/new-skill.toml\n"
