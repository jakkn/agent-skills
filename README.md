# agent-skills

Agent skills in the open `SKILL.md` format. They work in Claude Code, Codex, Cursor, Gemini CLI, Copilot and other harnesses.

| Skill | What it does |
|---|---|
| `cli-design` | Design, build and review CLI tools in any language |

## Install

**Any harness** (via [skills](https://github.com/vercel-labs/skills)):

```bash
npx skills add jakkn/agent-skills --skill cli-design -g
```

`-g` installs for your user rather than the current project. Add `-a claude-code -a codex` to choose agents, or leave it out to auto-detect.

**Claude Code plugin** (alternative):

```bash
claude plugin marketplace add jakkn/agent-skills
claude plugin install cli-design@agent-skills
```

Private repo: the machine needs git access to GitHub, through an SSH key or `gh auth login && gh auth setup-git`.

## Update

```bash
npx skills update -g
```

```bash
claude plugin marketplace update agent-skills && claude plugin update cli-design@agent-skills
```

Bump `version` in `.claude-plugin/marketplace.json` on every release, or Claude Code keeps its cached copy.

## Layout

- `skills/<name>/`: the skills (all that gets installed)
- `evals/<name>/`: test cases for skill-creator / `claude plugin eval`
- `.claude-plugin/marketplace.json`: the Claude Code plugin manifest
