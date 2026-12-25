# Awesome Claude Skills [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> A curated list of Claude Agent Skills. CI checks every SKILL.md each week: it is there, and its name and description follow the spec.

A skill is a folder with a `SKILL.md` file that teaches Claude one job. The list holds single skills and packs of skills, links only. Each entry shows its author, its license and whether it ships scripts. The check proves format and liveness, not safety: read a skill before you use it.

**Add your skill:**

1. Fork this repo. Create `entries/<slug>.toml` from the template in [AGENTS.md](AGENTS.md).
2. repo = owner/name. path = the folder that holds SKILL.md ("." for the repo root).
3. Change no other file. README.md and skills.json are generated after merge.
4. Open a pull request to `develop`. One entry per PR.

CI checks that SKILL.md exists at path and that name and description are valid. Green PRs are reviewed within 48 hours and merged with a merge commit. Plugins and marketplaces belong in [awesome-claude-plugins](https://github.com/NHTanvir/awesome-claude-plugins).
