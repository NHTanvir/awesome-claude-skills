# What is a Claude skill (SKILL.md)?

A skill is a folder with a file named `SKILL.md`. The file starts with a short YAML block, then gives instructions in Markdown. Claude reads the name and description of every installed skill, and loads the rest only when your request matches.

```
pdf-forms/
├── SKILL.md          required
├── scripts/          optional: code that Claude may run
├── references/       optional: longer documents, read when needed
└── assets/           optional: templates and other files
```

```markdown
---
name: pdf-forms
description: Fills and checks PDF forms from a field map. Use when the user has a PDF form.
---

1. Read the field map.
2. ...
```

## The two required fields

| Field | Rule |
| --- | --- |
| `name` | 1-64 characters: `a-z`, `0-9` and single hyphens, no hyphen at the start or end. It equals the folder name. |
| `description` | 1-1024 characters. Says what the skill does and when to use it. |

Claude also refuses names that contain `claude` or `anthropic`. Claude Code accepts a skill without a `name`; this list does not, because other tools need it.

## Install a skill in Claude Code

Copy the skill's folder, not only `SKILL.md`:

| For | Folder |
| --- | --- |
| You, in every project | `~/.claude/skills/<name>/` |
| Everyone who works on one project | `.claude/skills/<name>/` in the repository |

Then ask for the task, or type `/<name>`.

Sources: the [Agent Skills specification](https://agentskills.io/specification) and the [Claude Code skills docs](https://code.claude.com/docs/en/skills), read on 2026-12-23.
