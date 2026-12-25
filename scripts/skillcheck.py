"""Check that a skill exists on GitHub and that its SKILL.md follows the Agent Skills spec.

Usage: python scripts/skillcheck.py entries/<slug>.toml ...
Exit codes: 0 passed (warnings are printed), 1 a definite problem.
Nothing is downloaded except file names and SKILL.md files. Set GITHUB_TOKEN for the API limit.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import BoundedSemaphore

from common import Json, folder, read_entry

API = "https://api.github.com/repos"
RAW = "https://raw.githubusercontent.com"
NO_ANSWER = 0
CONNECTIONS = 16
SCRIPT_SUFFIXES = tuple(
    ".py .sh .bash .zsh .js .mjs .cjs .ts .tsx .rb .pl .php .ps1 .bat .cmd .lua .go .rs".split()
)
EXECUTABLE_MODE = "100755"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
KEY = re.compile(r"([A-Za-z0-9_-]+):(?:[ \t]+(.*))?")
LICENSE_FILE = re.compile(r"(?i)^(licen[cs]e|copying)")
TAG = re.compile(r"</?[A-Za-z][^<>]*>")
Fetch = Callable[[str], tuple[int, str]]


class RateLimitedError(Exception):
    """GitHub refused more requests; no verdict can be given."""


class NoAnswerError(Exception):
    """A timeout, connection error or 5xx; no verdict can be given."""


class MissingError(Exception):
    """The repository, folder or SKILL.md does not exist."""


class InvalidError(Exception):
    """The frontmatter breaks a rule of the spec."""


class UnparsedError(Exception):
    """YAML that this small parser cannot read; the skill may still be fine."""


def http_fetch(url: str) -> tuple[int, str]:
    """HTTP status and body; NO_ANSWER for a timeout or connection error."""
    headers = {"User-Agent": "awesome-list-health-check"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith((f"{API}/", f"{RAW}/")):
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(
            urllib.request.Request(url, headers=headers), timeout=25
        ) as response:
            return response.status, response.read().decode("utf-8-sig", errors="replace")
    except urllib.error.HTTPError as exc:
        limited = exc.headers.get("X-RateLimit-Remaining") == "0" or exc.headers.get("Retry-After")
        if exc.code == 429 or (exc.code == 403 and limited):
            raise RateLimitedError(url) from exc
        return exc.code, ""
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        return NO_ANSWER, ""


class GitHub:
    """Reads repo data through `fetch` and keeps each answer for the length of one run."""

    def __init__(self, fetch: Fetch = http_fetch) -> None:
        self._fetch = fetch
        self._seen: dict[str, tuple[int, str]] = {}
        self._slots = BoundedSemaphore(CONNECTIONS)

    def _get(self, url: str) -> str | None:
        """The body, or None when GitHub says there is nothing at this address."""
        if url not in self._seen:
            with self._slots:
                self._seen[url] = self._fetch(url)
        status, body = self._seen[url]
        if status == 200:
            return body
        if status in (404, 409, 410, 451):
            return None
        raise NoAnswerError(f"no answer from {url} (HTTP {status or 'timeout'})")

    def repo(self, name: str) -> Json:
        body = self._get(f"{API}/{name}")
        if body is None:
            raise MissingError(f"repository {name} not found")
        data: Json = json.loads(body)
        return data

    def files(self, name: str, path: str) -> dict[str, str]:
        """File path (relative to `path`) -> git mode, on the default branch."""
        ref = urllib.parse.quote(f"HEAD:{path}" if path else "HEAD")
        body = self._get(f"{API}/{name}/git/trees/{ref}?recursive=1")
        if body is None:
            return {}
        data = json.loads(body)
        if data.get("truncated"):
            raise NoAnswerError(f"the file list of {name} is too long for one request")
        return {str(n["path"]): str(n["mode"]) for n in data["tree"] if n["type"] != "tree"}

    def text(self, name: str, path: str) -> str | None:
        return self._get(f"{RAW}/{name}/HEAD/{urllib.parse.quote(path)}")


def _quoted(first: str, rest: list[str]) -> tuple[str, int]:
    """A quoted scalar that may span lines: (value, extra lines used)."""
    quote, text = first[0], first
    closed = re.compile(r"\"(?:[^\"\\]|\\.)*\"" if quote == '"' else r"'(?:[^']|'')*'", re.S)
    for used in range(len(rest) + 1):
        match = closed.match(text)
        if match:
            tail = text[match.end() :].strip()
            if tail and not tail.startswith("#"):
                raise UnparsedError("text after a closing quote")
            body = re.sub(r"\s*\n\s*", " ", match.group(0))
            if quote == "'":
                return body[1:-1].replace("''", "'"), used
            try:
                return str(json.loads(body)), used
            except json.JSONDecodeError as exc:
                raise UnparsedError("an escape in a quoted value") from exc
        if used < len(rest):
            text += "\n" + rest[used]
    raise UnparsedError("a quoted value that never closes")


def _block(style: str, lines: list[str]) -> str:
    """A `|` or `>` block scalar."""
    filled = [line for line in lines if line.strip()]
    indent = min((len(line) - len(line.lstrip(" ")) for line in filled), default=0)
    text = "\n".join(line[indent:] for line in lines).strip("\n")
    return text if style == "|" else re.sub(r"(?<!\n)\n(?!\n)", " ", text)


def _plain(first: str, rest: list[str]) -> str:
    parts = [first, *(line.strip() for line in rest)]
    text = " ".join(re.sub(r"(^|\s)#.*$", "", part).strip() for part in parts).strip()
    if re.search(r":(\s|$)", text):
        raise UnparsedError("an unquoted value that contains a colon and a space; quote it")
    return text


def parse_frontmatter(text: str) -> dict[str, str | None]:
    """Top-level scalars of the YAML frontmatter; nested values are None."""
    lines = text.replace("\r\n", "\n").split("\n")
    if lines[0].rstrip() != "---":
        raise InvalidError("SKILL.md must start with '---' on its first line")
    end = next((i for i, line in enumerate(lines[1:], 1) if line.rstrip() == "---"), None)
    if end is None:
        raise InvalidError("the frontmatter has no closing '---'")
    values: dict[str, str | None] = {}
    i = 1
    while i < end:
        line = lines[i]
        i += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = KEY.fullmatch(line.rstrip())
        if match is None:
            raise UnparsedError(f"line {i} is not 'key: value'")
        key, value = match.group(1), (match.group(2) or "").strip()
        start = i
        while i < end and (not lines[i].strip() or lines[i][0] in " \t" or lines[i][0:2] == "- "):
            i += 1
        rest = lines[start:i]
        if key in values:
            raise UnparsedError(f"the key '{key}' appears twice")
        if any(part.startswith("\t") for part in rest):
            raise UnparsedError("a tab used for indentation")
        values[key] = _scalar(key, value, rest)
    return values


def _scalar(key: str, value: str, rest: list[str]) -> str | None:
    wanted = key in ("name", "description", "license")
    if re.fullmatch(r"[|>][+-]?\d?[+-]?(\s+#.*)?", value):
        return _block(value[0], rest)
    if value[:1] in ("'", '"'):
        return _quoted(value, [line.strip() for line in rest])[0]
    if not wanted:
        return None if rest and not value else value
    if value[:1] in tuple("[{&*!%@`"):
        raise UnparsedError(f"'{key}' is not a plain or quoted string")
    filled = [line for line in rest if line.strip()]
    if not value and filled and re.match(r"\s*(-\s|[\w-]+:(\s|$))", filled[0]):
        return None
    return _plain(value, filled)


def check_frontmatter(text: str, folder_name: str, expected: str = "") -> dict[str, str | None]:
    """The parsed frontmatter, or InvalidError with the first broken rule."""
    values = parse_frontmatter(text)
    name, description = values.get("name"), values.get("description")
    if not name:
        raise InvalidError("the frontmatter has no 'name'")
    if len(name) > 64 or not NAME.fullmatch(name):
        raise InvalidError(
            f"name '{name}' must be 1-64 characters of a-z, 0-9 and single hyphens, "
            "with no hyphen at the start or end"
        )
    if "claude" in name or "anthropic" in name:
        raise InvalidError(f"name '{name}' contains a word that Claude reserves")
    if folder_name and name != folder_name:
        raise InvalidError(f"name '{name}' must equal the folder name '{folder_name}'")
    if expected and name != expected:
        raise InvalidError(f"the entry says name = '{expected}', SKILL.md says '{name}'")
    if not description or not description.strip():
        raise InvalidError("the frontmatter has no 'description'")
    if len(description) > 1024:
        raise InvalidError(f"the description has {len(description)} characters; the limit is 1024")
    return values


def tag_note(description: str | None) -> str | None:
    """The open spec allows tags; Claude's API refuses to upload such a skill."""
    match = TAG.search(description or "")
    return (
        f"the description contains the tag {match.group(0)}, which Claude's API refuses"
        if match
        else None
    )


def ships_scripts(files: dict[str, str]) -> bool:
    """A file under scripts/, a file with the executable bit, or a file with a script suffix."""
    return any(
        "/scripts/" in f"/{path}"
        or mode == EXECUTABLE_MODE
        or path.lower().endswith(SCRIPT_SUFFIXES)
        for path, mode in files.items()
    )


def _check_skill(hub: GitHub, entry: Json, files: dict[str, str]) -> Json:
    root = folder(entry)
    if "SKILL.md" not in files:
        close = next((path for path in files if path.lower() == "skill.md"), None)
        hint = f"; found {close}, the name is case-sensitive" if close else ""
        raise MissingError(f"no SKILL.md at {root or 'the repo root'} in {entry['repo']}{hint}")
    text = hub.text(entry["repo"], f"{root}/SKILL.md".lstrip("/"))
    if text is None:
        raise MissingError(f"SKILL.md at {root or 'the repo root'} cannot be read")
    values = check_frontmatter(text, root.split("/")[-1], entry["name"])
    note = tag_note(values["description"])
    return {**({"note": note} if note else {}), "licensed": bool(values.get("license"))}


def _check_pack(hub: GitHub, entry: Json, files: dict[str, str]) -> Json:
    """Every <name>/SKILL.md below the path; the pack needs at least two valid skills."""
    root = folder(entry)
    paths = sorted(path for path in files if path.endswith("/SKILL.md"))
    if len(paths) < 2:
        raise MissingError(
            f"found {len(paths)} <name>/SKILL.md below {root or 'the repo root'}; a pack needs two"
        )
    with ThreadPoolExecutor(CONNECTIONS) as pool:
        texts = list(
            pool.map(lambda path: hub.text(entry["repo"], f"{root}/{path}".lstrip("/")), paths)
        )
    bad, unparsed = [], []
    for path, text in zip(paths, texts, strict=True):
        try:
            check_frontmatter(text or "", path.split("/")[-2])
        except InvalidError as exc:
            bad.append(f"{path}: {exc}")
        except UnparsedError as exc:
            unparsed.append(f"{path}: {exc}")
    valid = len(paths) - len(bad) - len(unparsed)
    result: Json = {"skills": len(paths), "valid": valid}
    if bad or unparsed:
        result["note"] = "; ".join((bad + unparsed)[:3])
    if len(paths) - len(bad) < 2:
        raise InvalidError(f"only {len(paths) - len(bad)} valid skills; {result['note']}")
    return result


def check(hub: GitHub, entry: Json) -> Json:
    """Facts about the skill folder. Raises one of the errors above when there is no pass."""
    files = hub.files(entry["repo"], folder(entry))
    if not files:
        raise MissingError(f"no folder '{entry['path']}' in {entry['repo']}")
    result = (_check_skill if entry["kind"] == "skill" else _check_pack)(hub, entry, files)
    has_file = any(LICENSE_FILE.match(path) for path in files)
    licensed = has_file or result.pop("licensed", False)
    return {**result, "has_scripts": ships_scripts(files), "own_license": licensed}


def check_submission(hub: GitHub, entry: Json) -> tuple[list[str], list[str]]:
    """(problems, warnings) for one new or changed entry."""
    problems: list[str] = []
    warnings: list[str] = []
    try:
        if hub.repo(entry["repo"]).get("archived"):
            problems.append(f"{entry['repo']} is archived")
        found = check(hub, entry)
        if found["has_scripts"] != entry["has_scripts"]:
            problems.append(
                f"has_scripts must be {str(found['has_scripts']).lower()}: the folder "
                f"{'ships' if found['has_scripts'] else 'does not ship'} scripts"
            )
        if "note" in found:
            share = (
                f"{found['valid']} of {found['skills']} skills pass; " if "skills" in found else ""
            )
            warnings.append(f"{share}{found['note']}")
    except (MissingError, InvalidError) as exc:
        problems.append(str(exc))
    except UnparsedError as exc:
        warnings.append(f"the frontmatter was not read ({exc}); the maintainer checks it by hand")
    except (NoAnswerError, RateLimitedError) as exc:
        warnings.append(f"GitHub gave no answer ({exc}); not checked")
    return problems, warnings


def main(argv: list[str], fetch: Fetch = http_fetch) -> int:
    hub = GitHub(fetch)
    actions = os.environ.get("GITHUB_ACTIONS") == "true"
    failed = False
    for arg in argv:
        entry, error = read_entry(Path(arg))
        problems, warnings = check_submission(hub, entry) if entry else ([str(error)], [])
        failed = failed or bool(problems)
        for level, messages in (("error", problems), ("warning", warnings)):
            for message in messages:
                print(f"::{level}::{message}" if actions else f"{level}: {arg}: {message}")
        if not problems and not warnings:
            print(f"{arg}: SKILL.md is there and valid")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
