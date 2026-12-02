---
type: llm
focus: trace
weight: 1
---

Interactive detection uses a real isatty check (e.g. golang.org/x/term IsTerminal), not an os.ModeCharDevice file-mode test, so a run with stdin from /dev/null (as in cron) fails with the confirmation flag to pass instead of prompting
