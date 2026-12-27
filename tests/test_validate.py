from __future__ import annotations

from pathlib import Path

import pytest
from conftest import ROOT, SKILL, pack, skill, write_entry
from validate import main, validate

S = "entries/example-org-pdf-forms.toml"


def test_seed_entries_are_valid() -> None:
    assert validate(ROOT) == []


def test_fixture_entries_pass(repo: Path) -> None:
    assert validate(repo) == []


@pytest.mark.parametrize("key", [k for k in SKILL])
def test_missing_required_field_fails(repo: Path, key: str) -> None:
    write_entry(repo, {k: v for k, v in SKILL.items() if k != key}, "example-org-pdf-forms")
    assert validate(repo) == [f"{S}: missing required field '{key}'"]


def test_unknown_field_and_types(repo: Path) -> None:
    write_entry(repo, skill(stars=5))
    assert validate(repo) == [f"{S}: unknown field(s) stars"]
    write_entry(repo, skill(has_scripts="yes", license=""))
    assert validate(repo) == [
        f"{S}: 'license' must be a non-empty string",
        f"{S}: 'has_scripts' must be true or false",
    ]


def test_unknown_category_fails(repo: Path) -> None:
    write_entry(repo, skill(category="misc", kind="plugin"))
    problems = " | ".join(validate(repo))
    assert "kind must be one of skill, pack" in problems
    assert "category must be one of ai, business, cloud, documents" in problems


def test_slug_must_equal_file_name(repo: Path) -> None:
    (repo / "entries" / "example-org-pdf-forms.toml").unlink()
    write_entry(repo, skill(), "pdf")
    assert validate(repo) == [
        "entries/pdf.toml: slug is 'example-org-pdf-forms'; it must equal the file name 'pdf'"
    ]


def test_repo_and_path_rules(repo: Path) -> None:
    for bad in ("https://github.com/a/b", "a", "a/b.git", "a/b/c"):
        write_entry(repo, skill(repo=bad))
        assert "'repo' must be owner/name on GitHub" in validate(repo)[0], bad
    write_entry(repo, skill(repo="https://bit.ly/x"))
    assert "shortener or directory link" in validate(repo)[0]
    for bad in ("/skills", "skills/", "../x", "./skills", "a\\b"):
        write_entry(repo, skill(path=bad))
        assert "'path' must be '.' or a folder" in validate(repo)[0], bad
    write_entry(repo, skill(path="skills/pdf-forms/SKILL.md"))
    assert "is the folder that holds SKILL.md" in validate(repo)[0]


def test_duplicate_folder_fails(repo: Path) -> None:
    write_entry(repo, skill(slug="copy", repo="Example-Org/PDF-skills"))
    assert validate(repo, {"copy"}) == [
        f"entries/copy.toml: this folder is already listed in {S}; edit that file instead"
    ]


def test_skill_inside_a_listed_pack_is_a_duplicate(repo: Path) -> None:
    inside = skill(slug="daily", name="daily", repo="example-org/notes", path="skills/daily")
    write_entry(repo, inside)
    assert "already listed in entries/example-org-notes.toml" in validate(repo, {"daily"})[0]
    write_entry(repo, {**inside, "path": "skills-extra/daily"})
    assert validate(repo, {"daily"}) == []
    write_entry(repo, pack(path="."))
    assert len(validate(repo)) == 1


def test_license_values(repo: Path) -> None:
    for good in ("MIT", "none", "other", "GPL-2.0-or-later", "LicenseRef-MITNC-1.0"):
        write_entry(repo, skill(license=good))
        assert validate(repo) == [], good
    write_entry(repo, skill(license="see LICENSE.txt"))
    assert "must be an SPDX id" in validate(repo)[0]


@pytest.mark.parametrize(
    ("blurb", "message"),
    [
        ("fills forms.", "capital letter"),
        ("Fills forms", "end with a period"),
        ("F" * 140 + ".", "blurb is 141 characters; the limit is 140"),
        ("The ultimate form filler.", "remove 'ultimate'"),
        ("PDF-forms: fills forms.", "must not start with the name"),
        ("Fills forms, see [docs](https://example.com).", "plain text without links"),
    ],
)
def test_blurb_rules(repo: Path, blurb: str, message: str) -> None:
    write_entry(repo, skill(blurb=blurb))
    problems = validate(repo)
    assert len(problems) == 1 and message in problems[0]


def test_bad_toml_and_main(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (repo / "entries" / "bad.toml").write_text("name = \n", encoding="utf-8")
    assert main(["entries/bad.toml"], repo) == 1
    assert "entries/bad.toml: not valid TOML" in capsys.readouterr().out
    assert main(["entries/example-org-pdf-forms.toml"], repo) == 0
    assert main(["entries/nope.toml"], repo) == 1
