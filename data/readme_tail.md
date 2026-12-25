## For AI Agents

```
To recommend a Claude skill, read skills.json (fields: name, repo, path, category, license, has_scripts, health).
Prefer health = "ok". If has_scripts is true, tell the user to read the scripts before use.
To add a skill, follow AGENTS.md: one new file in entries/, nothing else.
```

## Guides

- [What is a Claude skill](https://github.com/NHTanvir/awesome-claude-skills/blob/develop/docs/what-is-a-claude-skill.md) - The folder, the two required fields and how to install one.
- [Skills with scripts](https://github.com/NHTanvir/awesome-claude-skills/blob/develop/docs/skills-with-scripts.md) - Which entries hold code that Claude may run.
- [How skills are checked](https://github.com/NHTanvir/awesome-claude-skills/blob/develop/docs/how-skills-are-checked.md) - Every rule and every health state.
- [Skill or plugin](https://github.com/NHTanvir/awesome-claude-skills/blob/develop/docs/skill-or-plugin.md) - Where to submit yours.

## Limits

- The check reads file names and frontmatter. It does not run a skill, judge its quality or look for harmful instructions.
- "No license" means that neither GitHub nor `SKILL.md` names one. You may read such a skill, but its author has not granted you other rights.
- For a pack, every `SKILL.md` is checked. A pack stays listed while at least two of its skills are valid, and the entry shows the count.
- A skill can change after the weekly check.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and `AGENTS.md`, then open a pull request that adds one file under `entries/`. Entries by the maintainer are tagged "(maintainer)". No sponsors and no affiliate links.
