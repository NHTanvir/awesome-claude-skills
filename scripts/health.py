"""Run the skill check on every entry and write data/health.json.

Usage: python scripts/health.py [--no-write] [--report PATH] [--now YYYY-MM-DD]
Exit codes: 0 nothing to report, 1 something to report, 3 rate limited (nothing written).
Set GITHUB_TOKEN: without it the GitHub API allows 60 requests an hour.
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from common import ROOT, Json, load_entries
from skillcheck import (
    CONNECTIONS,
    Fetch,
    GitHub,
    InvalidError,
    MissingError,
    NoAnswerError,
    RateLimitedError,
    UnparsedError,
    check,
    http_fetch,
)

STALE_AFTER = timedelta(days=365)


def _state(hub: GitHub, entry: Json, today: date) -> Json:
    """State, note and facts for one entry; the first problem found decides the state."""
    result: Json = {}
    try:
        data = hub.repo(entry["repo"])
        result["license"] = (data.get("license") or {}).get("spdx_id")
        result["pushed_at"] = data["pushed_at"]
        if str(data["full_name"]).lower() != entry["repo"].lower():
            result["moved_to"] = data["full_name"]
        if data.get("archived"):
            return {**result, "state": "archived", "note": "repository is archived"}
        result |= check(hub, entry)
        pushed = datetime.fromisoformat(str(data["pushed_at"]).replace("Z", "+00:00")).date()
        if today - pushed > STALE_AFTER:
            return {**result, "state": "stale", "note": f"no push since {pushed}"}
        return {**result, "state": "ok"}
    except MissingError as exc:
        return {**result, "state": "missing", "note": str(exc)}
    except InvalidError as exc:
        return {**result, "state": "invalid", "note": str(exc)}
    except UnparsedError as exc:
        return {**result, "state": "unparsed", "note": str(exc)}
    except NoAnswerError as exc:
        return {**result, "state": "unknown", "note": str(exc)}


def check_all(entries: list[Json], fetch: Fetch, today: date) -> Json:
    hub = GitHub(fetch)
    with ThreadPoolExecutor(CONNECTIONS) as pool:
        results = list(pool.map(lambda e: _state(hub, e, today), entries))
    named = {entry["slug"]: result for entry, result in zip(entries, results, strict=True)}
    return {"checked": today.isoformat(), "entries": dict(sorted(named.items()))}


def report(health: Json, entries: list[Json]) -> str:
    lines = []
    declared = {entry["slug"]: entry for entry in entries}
    for slug, info in health["entries"].items():
        name, entry = f"entries/{slug}.toml", declared[slug]
        if info["state"] != "ok" or info.get("note"):
            valid = f"{info['valid']} of {info['skills']} valid; " if "skills" in info else ""
            lines.append(f"- {info['state']}: {name} ({valid}{info.get('note', '')})")
        if info.get("moved_to"):
            lines.append(f'- moved: {name}, set repo = "{info["moved_to"]}"')
        if info.get("has_scripts", entry["has_scripts"]) != entry["has_scripts"]:
            lines.append(f"- scripts flag: {name}, set has_scripts = {info['has_scripts']}".lower())
        detected = info.get("license")
        if detected not in (None, "NOASSERTION", entry["license"]):
            lines.append(f"- license: {name} says {entry['license']}, GitHub says {detected}")
        elif entry["license"] == "none" and (detected or info.get("own_license")):
            lines.append(f"- license: {name} says none, but the skill or its repo names one")
    if not lines:
        return f"All entries are healthy (checked {health['checked']}).\n"
    return "\n".join([f"Skill health, {health['checked']}:", "", *lines]) + "\n"


def main(argv: list[str], root: Path = ROOT, fetch: Fetch = http_fetch) -> int:
    def option(name: str) -> str | None:
        return argv[argv.index(name) + 1] if name in argv else None

    now = option("--now")
    today = date.fromisoformat(now) if now else datetime.now(UTC).date()
    entries = load_entries(root)
    try:
        health = check_all(entries, fetch, today)
    except RateLimitedError as exc:
        print(f"rate limited ({exc}); nothing was marked", file=sys.stderr)
        return 3
    if "--no-write" not in argv:
        path = root / "data" / "health.json"
        path.write_text(json.dumps(health, indent=2) + "\n", encoding="utf-8")
    text = report(health, entries)
    print(text, end="")
    target = option("--report")
    if target:
        Path(target).write_text(text, encoding="utf-8")
    return 0 if text.startswith("All entries are healthy") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
