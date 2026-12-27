from __future__ import annotations

from pathlib import Path

import pytest
from conftest import FakeGitHub, pack, skill, skill_md, write_entry
from skillcheck import GitHub, RateLimitedError, check, check_submission, main

ROOT_FILE = "skills/pdf-forms/SKILL.md"


def submit(github: FakeGitHub, entry: dict[str, object]) -> tuple[list[str], list[str]]:
    return check_submission(GitHub(github), entry)


def pdf(github: FakeGitHub) -> dict[str, str]:
    return github.files["example-org/pdf-skills"]


def test_valid_skill_and_pack_pass(github: FakeGitHub) -> None:
    assert submit(github, skill()) == ([], [])
    assert submit(github, pack()) == ([], [])


def test_skill_md_missing_at_path_fails(github: FakeGitHub) -> None:
    problems, _ = submit(github, skill(path="skills"))
    assert problems == ["no SKILL.md at skills in example-org/pdf-skills"]
    problems, _ = submit(github, skill(path="skills/none"))
    assert problems == ["no folder 'skills/none' in example-org/pdf-skills"]
    pdf(github)["skills/pdf-forms/skill.md"] = pdf(github).pop(ROOT_FILE)
    assert "found skill.md, the name is case-sensitive" in submit(github, skill())[0][0]


def test_entry_name_must_match_skill_md(github: FakeGitHub) -> None:
    problems, _ = submit(github, skill(name="forms"))
    assert problems == ["the entry says name = 'forms', SKILL.md says 'pdf-forms'"]


def test_has_scripts_mismatch_fails(github: FakeGitHub) -> None:
    assert submit(github, skill(has_scripts=False))[0] == [
        "has_scripts must be true: the folder ships scripts"
    ]
    del pdf(github)["skills/pdf-forms/scripts/fill.py"]
    assert submit(github, skill())[0] == [
        "has_scripts must be false: the folder does not ship scripts"
    ]


@pytest.mark.parametrize(
    ("path", "mode", "expected"),
    [
        ("scripts/data.txt", "100644", True),
        ("tools/run", "100755", True),
        ("helper.PY", "100644", True),
        ("references/guide.md", "100644", False),
        ("assets/template.html", "100644", False),
    ],
)
def test_what_counts_as_a_script(github: FakeGitHub, path: str, mode: str, expected: bool) -> None:
    files = {ROOT_FILE: skill_md("pdf-forms"), f"skills/pdf-forms/{path}": ""}
    github.files["example-org/pdf-skills"] = files
    github.modes[f"skills/pdf-forms/{path}"] = mode
    assert check(GitHub(github), skill())["has_scripts"] is expected


def test_archived_and_missing_repo_fail(github: FakeGitHub) -> None:
    github.meta["example-org/pdf-skills"]["archived"] = True
    assert submit(github, skill())[0] == ["example-org/pdf-skills is archived"]
    assert submit(github, skill(repo="nobody/none"))[0] == ["repository nobody/none not found"]


def test_unparsed_and_xml_tag_only_warn(github: FakeGitHub) -> None:
    pdf(github)[ROOT_FILE] = skill_md("pdf-forms", "Use when: asked")
    problems, warnings = submit(github, skill())
    assert problems == [] and "the maintainer checks it by hand" in warnings[0]
    pdf(github)[ROOT_FILE] = skill_md("pdf-forms", "Reads <form> tags.")
    problems, warnings = submit(github, skill())
    assert problems == [] and "contains the tag <form>" in warnings[0]


def test_rate_limit_and_no_answer_only_warn(github: FakeGitHub) -> None:
    def limited(url: str) -> tuple[int, str]:
        raise RateLimitedError(url)

    problems, warnings = check_submission(GitHub(limited), skill())
    assert problems == [] and "not checked" in warnings[0]
    github.status = {"/git/trees/": 502}
    problems, warnings = submit(github, skill())
    assert problems == [] and "HTTP 502" in warnings[0]


def test_pack_counts_valid_skills(github: FakeGitHub) -> None:
    files = github.files["example-org/notes"]
    files["skills/deep/monthly/SKILL.md"] = skill_md("wrong-name")
    result = check(GitHub(github), pack())
    assert (result["skills"], result["valid"]) == (3, 2)
    assert "must equal the folder name 'monthly'" in result["note"]
    del files["skills/weekly/SKILL.md"]
    assert "only 1 valid skills" in submit(github, pack())[0][0]
    del files["skills/deep/monthly/SKILL.md"]
    assert "a pack needs two" in submit(github, pack())[0][0]


def test_skill_at_the_repo_root(github: FakeGitHub) -> None:
    github.add("example-org/solo", {"SKILL.md": skill_md("solo-skill")})
    entry = skill(repo="example-org/solo", path=".", name="solo-skill", has_scripts=False)
    assert submit(github, entry) == ([], [])


def test_main_exit_codes(
    repo: Path,
    github: FakeGitHub,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    good = str(repo / "entries" / "example-org-pdf-forms.toml")
    assert main([good], github) == 0
    assert "SKILL.md is there and valid" in capsys.readouterr().out
    write_entry(repo, skill(has_scripts=False))
    assert main([good], github) == 1
    assert "::error::has_scripts must be true" in capsys.readouterr().out
