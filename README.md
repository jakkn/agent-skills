# agent-skills

Claude Code plugin marketplace.

| Plugin | What it does |
|---|---|
| `cli-design` | Design, build and review CLI tools (any language). Invoked as `cli-design:cli-design`. |

## Install (once per machine)

```bash
claude plugin marketplace add jakkn/agent-skills
claude plugin install cli-design@agent-skills
```

Private repo: the machine needs git access to GitHub, through an SSH key or `gh auth login && gh auth setup-git`. With HTTPS only, also set `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1`.

## Update

```bash
claude plugin marketplace update agent-skills
claude plugin update cli-design@agent-skills
```

Bump `version` in `plugins/cli-design/.claude-plugin/plugin.json` on every release, or machines keep the cached copy.
