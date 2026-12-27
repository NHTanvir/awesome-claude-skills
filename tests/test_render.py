from __future__ import annotations

import json
from pathlib import Path

from common import ROOT, load_entries
from conftest import PACK, SKILL, skill, write_entry
from render import item, main, outputs

EMPTY: dict[str, object] = {"checked": None, "entries": {}}


def health(slug: str, **info: object) -> dict[str, object]:
    return {"checked": "2026-12-23", "entries": {slug: {"state": "ok", **info}}}


def test_skill_item() -> None:
    assert item(SKILL, EMPTY) == (
        "- [`pdf-forms`](https://github.com/example-org/pdf-skills/tree/HEAD/skills/pdf-forms) - "
        "Fills and checks PDF forms from a field map. By `example-org`, Apache-2.0, "
        "**ships scripts**."
    )


def test_pack_item_shows_count_and_state() -> None:
    line = item({**PACK, "license": "none"}, health("example-org-notes", skills=5, valid=5))
    assert line.endswith("By `example-org`, 5 skills, no license.")
    line = item(PACK, health("example-org-notes", skills=5, valid=4, state="stale"))
    assert line.endswith("By `example-org`, 5 skills, 4 valid, MIT, stale.")
    assert item({**PACK, "maintainer": True, "path": "."}, EMPTY).endswith("MIT, (maintainer).")


def test_unknown_state_is_not_shown_in_the_readme() -> None:
    assert "unknown" not in item(SKILL, health("example-org-pdf-forms", state="unknown"))


def test_readme_counts_sections_and_order(repo: Path) -> None:
    data = health("example-org-notes", skills=2, valid=2)
    (repo / "data" / "health.json").write_text(json.dumps(data))
    readme = outputs(repo)[repo / "README.md"]
    assert "**1 single skill and 1 pack** with 2 skills, last checked on 2026-12-23." in readme
    assert readme.index("## Documents and Office Files") < readme.index("## Writing, Notes")
    assert "## Security" not in readme


def test_skills_json(repo: Path) -> None:
    data = json.loads(outputs(repo)[repo / "skills.json"])
    assert data["count"] == 2 and [s["name"] for s in data["skills"]] == ["notes", "pdf-forms"]
    first = data["skills"][1]
    assert first["has_scripts"] is True and first["health"] == "unchecked"
    assert first["url"].endswith("/tree/HEAD/skills/pdf-forms")


def test_docs_pages(repo: Path) -> None:
    files = outputs(repo)
    page = files[repo / "docs" / "categories" / "documents.md"]
    assert "[pdf-forms]" in page and "[notes]" not in page
    scripts = files[repo / "docs" / "skills-with-scripts.md"]
    with_scripts, _, text_only = scripts.partition("## Text only (1)")
    assert "[pdf-forms]" in with_scripts and "[notes]" in text_only


def test_check_flag(repo: Path) -> None:
    assert main([], repo) == 0 and main(["--check"], repo) == 0
    write_entry(repo, skill(blurb="Fills forms."))
    assert main(["--check"], repo) == 1


def test_every_seed_entry_is_in_the_readme() -> None:
    readme = outputs(ROOT)[ROOT / "README.md"]
    assert all(entry["blurb"] in readme for entry in load_entries(ROOT))
