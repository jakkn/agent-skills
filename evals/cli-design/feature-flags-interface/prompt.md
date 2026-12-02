---
tags: [skill-creator]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We're building a CLI for our feature-flag service so devs stop clicking around the web UI. It needs to create flags, list them, turn them on/off per environment (dev, staging, prod), see a flag's history, and delete flags. Don't write code yet — just design the command interface: commands, flags, output, and what --help looks like.
