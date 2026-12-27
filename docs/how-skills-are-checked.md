# How are skills checked for this list?

`scripts/skillcheck.py` runs on each pull request. `scripts/health.py` runs the same check on every entry once a week. Both read GitHub only. Nothing is installed or run.

## Checks

1. The repository exists and is not archived.
2. `SKILL.md` is in the folder given as `path`, with that exact spelling.
3. The file starts with `---`, and the frontmatter closes with `---`.
4. `name` is 1-64 characters of `a-z`, `0-9` and single hyphens. It equals the folder name and the `name` in the entry. It does not contain `claude` or `anthropic`.
5. `description` is 1-1024 characters.
6. `has_scripts` in the entry matches the folder: a file under `scripts/`, a file with the executable bit, or a file with a script suffix such as `.py`, `.sh`, `.js` or `.ts`.

For a skill at the root of a repository, the folder-name rule does not apply.

A pack needs at least two valid skills. Every `SKILL.md` below its `path` is checked, and the entry shows how many are valid.

## Health states

| State | Meaning |
| --- | --- |
| `ok` | Every check passed. |
| `invalid` | The frontmatter breaks a rule. |
| `missing` | The repository, the folder or `SKILL.md` is gone. |
| `archived` | The repository is archived. |
| `stale` | No push for 12 months. |
| `unparsed` | Our small YAML reader could not read the frontmatter. The skill may be fine. |
| `unknown` | GitHub gave no answer. The entry is checked again next week. |

A description with an XML tag gets a note, not a failure: the open spec allows it, but Claude's API refuses to upload such a skill.

## What the check does not do

It does not say that a skill is safe or good. A valid skill can still give harmful instructions. The maintainer reads each new skill and its scripts by hand, once, before the merge.
