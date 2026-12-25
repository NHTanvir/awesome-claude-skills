# Contributing

The steps and the template are in [AGENTS.md](AGENTS.md). This page is the selection policy.

## Selection criteria

- It is a skill or a pack of skills: folders with a `SKILL.md` that follows the [Agent Skills specification](https://agentskills.io/specification), in a public GitHub repository.
- It does one job that a reader can name after reading the blurb.
- The repository is not archived.
- The blurb says what the skill does, in your own words.

Not accepted: plugins, marketplaces, MCP servers, subagents and prompts; copies of someone else's skill; blurbs with marketing claims; shortener links; and skills that download and run remote code or ask for secrets.

## Review

- A correct one-file PR passes `pr.yml`. Every PR gets an answer within 48 hours.
- The maintainer reads `SKILL.md` and the scripts by hand before merging.
- PRs are merged with a merge commit, never squashed, so your commit stays in the history.
- After the merge, `render.yml` rebuilds the generated files.
- A weekly job repeats the check for every entry and updates one "Skill health" issue. The states are in [docs/how-skills-are-checked.md](docs/how-skills-are-checked.md).

## Maintainer setup (once)

```sh
gh api -X PUT repos/NHTanvir/awesome-claude-skills/actions/permissions/fork-pr-contributor-approval \
  -f approval_policy=first_time_contributors_new_to_github
gh repo edit NHTanvir/awesome-claude-skills --add-topic awesome,awesome-list,claude-skills,agent-skills,awesome-claude-skills,claude-code-skills,claude-code,claude \
  --add-topic claude-ai,anthropic,skill-md,skills,ai-agents,coding-agents \
  --description "awesome-claude-skills is a curated list of Claude Agent Skills where every SKILL.md is machine-checked weekly and submissions are reviewed within 48 hours"
```

The first command lets `pr.yml` run on most first-time contributors' PRs without a click. The second is needed because awesome-lint fails without a description and the topics `awesome` and `awesome-list`. Merge only when `pr.yml` is green. Do not make it a required check, because `render.yml` pushes the generated files straight to `develop`.

## Development

```sh
uv sync
uv run ruff check . && uv run mypy && uv run pytest
uv run python scripts/validate.py
GITHUB_TOKEN=$(gh auth token) uv run python scripts/health.py
uv run python scripts/render.py
```
