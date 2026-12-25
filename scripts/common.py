"""Shared loading helpers for validate.py, skillcheck.py, pr_check.py, render.py and health.py."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
KINDS = ("skill", "pack")
REQUIRED = (
    "slug",
    "name",
    "repo",
    "path",
    "kind",
    "category",
    "blurb",
    "has_scripts",
    "license",
)
OPTIONAL = ("maintainer",)
GENERATED = ("README.md", "skills.json", "data/health.json", "docs/skills-with-scripts.md")
GENERATED_DIRS = ("docs/categories/",)
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
REPO = re.compile(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+")
Json = dict[str, Any]


def is_generated(path: str) -> bool:
    return path in GENERATED or path.startswith(GENERATED_DIRS)


def folder(entry: Json) -> str:
    """The skill folder inside its repo; "" is the repo root."""
    path = str(entry["path"]).strip("/")
    return "" if path == "." else path


def link(entry: Json) -> str:
    base = f"https://github.com/{entry['repo']}"
    return f"{base}/tree/HEAD/{folder(entry)}" if folder(entry) else base


def read_entry(path: Path) -> tuple[Json | None, str | None]:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8")), None
    except tomllib.TOMLDecodeError as exc:
        return None, f"entries/{path.name}: not valid TOML ({exc})"
    except UnicodeDecodeError:
        return None, f"entries/{path.name}: not UTF-8 text"


def load_entries(root: Path = ROOT) -> list[Json]:
    entries = []
    for path in sorted((root / "entries").glob("*.toml")):
        entry, error = read_entry(path)
        if entry is None:
            raise ValueError(error)
        entries.append(entry)
    return entries


def load_categories(root: Path = ROOT) -> list[Json]:
    data = tomllib.loads((root / "data" / "categories.toml").read_text(encoding="utf-8"))
    return list(data["category"])


def load_blocked(root: Path = ROOT) -> set[str]:
    lines = (root / "data" / "blocked_domains.txt").read_text(encoding="utf-8").splitlines()
    return {line.strip().lower() for line in lines if line.strip() and not line.startswith("#")}


def load_health(root: Path = ROOT) -> Json:
    path = root / "data" / "health.json"
    if not path.exists():
        return {"checked": None, "entries": {}}
    data: Json = json.loads(path.read_text(encoding="utf-8"))
    return data
