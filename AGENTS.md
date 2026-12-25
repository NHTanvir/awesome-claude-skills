# Submitting a skill (for AI agents and people)

1. Search `skills.json` for the same `repo` and `path`.
2. Confirm that `<path>/SKILL.md` exists on the default branch and has `name` and `description`.
3. Fork the repo, branch from `develop` and add `entries/<slug>.toml`. Change nothing else.
4. Run `python scripts/validate.py entries/<slug>.toml` and `python scripts/skillcheck.py entries/<slug>.toml` (Python 3.11+, no installs needed).
5. Open a PR to `develop` and tick the checklist. Fix red checks with new commits.

No fork? Use the "Add a skill" issue form; the maintainer creates the file.

## Template

```toml
slug = "example-org-pdf-forms"     # equals the file name; use <owner>-<name>
name = "pdf-forms"                 # the `name` in SKILL.md; for a pack, a short name for the pack
repo = "example-org/pdf-skills"    # owner/name on GitHub
path = "skills/pdf-forms"          # folder that holds SKILL.md; "." = repo root
kind = "skill"                     # skill | pack (path holds several <name>/SKILL.md)
category = "documents"             # an id from data/categories.toml
blurb = "Fills and checks PDF forms from a field map."   # what it does, at most 140 characters
has_scripts = true                 # CI compares this with the folder
license = "Apache-2.0"             # SPDX id, "other" for other terms, or "none"
maintainer = false                 # optional; true only for the maintainer of this list
```

`has_scripts` is true when the folder has a file under `scripts/`, a file with the executable bit, or a file with a script suffix such as `.py`, `.sh`, `.js` or `.ts`.

## What CI checks

1. Exactly one file changed, under `entries/`. `README.md`, `skills.json`, `data/health.json`, `docs/categories/` and `docs/skills-with-scripts.md` are generated.
2. Fields, types and values; the slug equals the file name; the folder is not listed yet, alone or as part of a pack; no blocked domains.
3. On GitHub: the repository is not archived, `SKILL.md` is at `path`, `name` and `description` are valid, and `has_scripts` matches the folder. A rate limit gives a warning, not a failure.
4. awesome-lint on the rendered README. ruff, mypy and pytest run only when a PR changes code.

## Common rejections

- "is generated after merge" -> remove `README.md` and `skills.json` from the PR.
- "no SKILL.md at" -> set `path` to the folder that holds it, with the exact spelling, or `"."`.
- The frontmatter is invalid -> fix `name` or `description` in your repo, then push a commit to run the check again.
- "one entry per PR" -> open one PR per entry. A folder of skills is one entry with `kind = "pack"`.
- A plugin or marketplace without a skill folder that works alone -> submit it to awesome-claude-plugins.
