"""Validate entries/*.toml without network access. Exit 1 and print each problem if any fail.

Usage: python scripts/validate.py                    (every entry)
       python scripts/validate.py entries/a.toml     (only these files, duplicates against all)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from common import (
    KINDS,
    OPTIONAL,
    REPO,
    REQUIRED,
    ROOT,
    SLUG,
    Json,
    folder,
    load_blocked,
    load_categories,
    read_entry,
)

MAX_BLURB = 140
STRINGS = ("slug", "name", "repo", "path", "kind", "category", "blurb", "license")
BOOLEANS = ("has_scripts", "maintainer")
LICENSE = re.compile(r"none|other|[A-Za-z0-9][A-Za-z0-9.+-]*")
SALES_WORDS = re.compile(
    r"#\s?1\b|\b(best|ultimate|leading|world[- ]class|revolutionary|game[- ]chang\w+|"
    r"cutting[- ]edge|blazing\w*|must[- ]have|unrivall?ed)\b",
    re.IGNORECASE,
)


def _check_types(label: str, entry: Json) -> list[str]:
    problems = [
        f"{label}: '{key}' must be a non-empty string"
        for key in STRINGS
        if not isinstance(entry[key], str) or not entry[key].strip()
    ]
    problems += [
        f"{label}: '{key}' must be true or false"
        for key in BOOLEANS
        if not isinstance(entry.get(key, False), bool)
    ]
    return problems


def _check_place(label: str, entry: Json, blocked: set[str]) -> list[str]:
    repo, path = entry["repo"], entry["path"]
    if any(domain in repo.lower().split("/") for domain in blocked):
        return [f"{label}: 'repo' is a shortener or directory link; give the GitHub owner/name"]
    if not REPO.fullmatch(repo) or repo.endswith(".git"):
        return [f"{label}: 'repo' must be owner/name on GitHub, without https:// or .git"]
    parts = path.split("/")
    if path != "." and ("\\" in path or any(part in ("", ".", "..") for part in parts)):
        return [f"{label}: 'path' must be '.' or a folder such as 'skills/pdf-forms'"]
    if parts[-1] == "SKILL.md":
        return [f"{label}: 'path' is the folder that holds SKILL.md, not the file"]
    return []


def _check_blurb(label: str, blurb: str, name: str) -> list[str]:
    problems = []
    if re.match(rf"{re.escape(name)}(?=[\s.,!?:-])", blurb, re.IGNORECASE):
        problems.append(f"{label}: blurb must not start with the name '{name}'")
    if not re.match(r"^[A-Z0-9]", blurb) or not blurb.endswith("."):
        problems.append(f"{label}: blurb must start with a capital letter and end with a period")
    if len(blurb) > MAX_BLURB:
        problems.append(f"{label}: blurb is {len(blurb)} characters; the limit is {MAX_BLURB}")
    if "://" in blurb or "](" in blurb or "`" in blurb:
        problems.append(f"{label}: blurb must be plain text without links or code")
    sales = SALES_WORDS.search(blurb)
    if sales:
        problems.append(f"{label}: blurb must say what it does; remove '{sales.group(0)}'")
    return problems


def check_entry(entry: Json, stem: str, categories: set[str], blocked: set[str]) -> list[str]:
    label = f"entries/{stem}.toml"
    problems = [f"{label}: missing required field '{key}'" for key in REQUIRED if key not in entry]
    unknown = set(entry) - set(REQUIRED) - set(OPTIONAL)
    if unknown:
        problems.append(f"{label}: unknown field(s) {', '.join(sorted(unknown))}")
    problems = problems or _check_types(label, entry)
    if problems:
        return problems
    if entry["slug"] != stem:
        problems.append(f"{label}: slug is '{entry['slug']}'; it must equal the file name '{stem}'")
    if not SLUG.fullmatch(stem):
        problems.append(f"{label}: the slug uses lowercase letters, digits and single hyphens only")
    if len(entry["name"]) > 64 or not SLUG.fullmatch(entry["name"]):
        problems.append(
            f"{label}: 'name' is the name in SKILL.md: at most 64 characters of a-z, 0-9 and "
            "single hyphens"
        )
    if entry["kind"] not in KINDS:
        problems.append(f"{label}: kind must be one of {', '.join(KINDS)}")
    if entry["category"] not in categories:
        problems.append(f"{label}: category must be one of {', '.join(sorted(categories))}")
    if not LICENSE.fullmatch(entry["license"]):
        problems.append(f"{label}: license must be an SPDX id, 'other' or 'none'")
    problems += _check_place(label, entry, blocked)
    problems += _check_blurb(label, entry["blurb"], entry["name"])
    return problems


def _overlap(entry: Json, other: Json) -> bool:
    """The same folder twice, or a skill inside a listed pack."""
    if entry["repo"].lower() != other["repo"].lower():
        return False
    mine, theirs = folder(entry), folder(other)
    if mine == theirs:
        return True
    for inner, outer, kind in (
        (mine, theirs, other.get("kind")),
        (theirs, mine, entry.get("kind")),
    ):
        if kind == "pack" and (not outer or inner.startswith(f"{outer}/")):
            return True
    return False


def validate(root: Path = ROOT, only: set[str] | None = None) -> list[str]:
    """Check every entry, or only the slugs in `only` (duplicates are checked against all)."""
    categories = {str(c["id"]) for c in load_categories(root)}
    blocked = load_blocked(root)
    problems: list[str] = []
    seen: list[tuple[str, Json]] = []
    for path in sorted((root / "entries").glob("*.toml")):
        selected = only is None or path.stem in only
        entry, error = read_entry(path)
        if entry is None:
            if selected:
                problems.append(str(error))
            continue
        if selected:
            problems += check_entry(entry, path.stem, categories, blocked)
        if not all(isinstance(entry.get(key), str) for key in ("repo", "path")):
            continue
        for stem, other in seen:
            if _overlap(entry, other) and (selected or stem in (only or ())):
                new, old = (path.stem, stem) if selected else (stem, path.stem)
                problems.append(
                    f"entries/{new}.toml: this folder is already listed in entries/{old}.toml; "
                    "edit that file instead"
                )
        seen.append((path.stem, entry))
    return problems


def main(argv: list[str], root: Path = ROOT) -> int:
    missing = [arg for arg in argv if not (root / "entries" / f"{Path(arg).stem}.toml").exists()]
    if missing:
        print("\n".join(f"{arg}: file not found" for arg in missing))
        return 1
    only = {Path(arg).stem for arg in argv} if argv else None
    problems = validate(root, only)
    for problem in problems:
        print(problem)
    checked = len(only) if only is not None else len(list((root / "entries").glob("*.toml")))
    print(f"{checked} entries checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
