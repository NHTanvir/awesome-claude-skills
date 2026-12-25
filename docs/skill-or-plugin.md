# Skill or plugin: where does mine go?

| You have | Submit it to |
| --- | --- |
| One folder with `SKILL.md` | This list, `kind = "skill"` |
| A folder with several `<name>/SKILL.md` | This list, `kind = "pack"` |
| `.claude-plugin/plugin.json` with hooks, commands, agents or MCP servers | [awesome-claude-plugins](https://github.com/NHTanvir/awesome-claude-plugins), `kind = "plugin"` |
| `.claude-plugin/marketplace.json` that lists several plugins | awesome-claude-plugins, `kind = "marketplace"` |
| Both a plugin manifest and a skills folder | Both lists: the skills here, the plugin there |
| An MCP server, a subagent or a prompt | Neither |

The test for this list is simple: is there a folder with a valid `SKILL.md` that someone can copy and use on its own? A skill that only works together with a plugin's hooks or server belongs with the plugin.
