---
name: cli-design
description: Design and build command-line tools that people and scripts both enjoy using — command structure, flags vs arguments, help text, stdout/stderr, exit codes, errors, prompts, color/TTY handling, config and env vars. Use this skill whenever the user is creating a new CLI, command, subcommand, or terminal tool in any language (Python, Go, Rust, Node, shell, …), even if they just say "make a script I can run from the terminal", "add a command for X", "wrap this in a CLI", or are picking flag names. Also use it to review or audit an existing CLI's UX ("is this CLI any good?", "review my argparse setup", "why does my tool break in pipes"). Language-agnostic; based on clig.dev, Heroku's CLI style guide, 12 Factor CLI Apps and Thoughtworks' CLI guidelines.
---

# CLI design

A CLI has two audiences at once: a human at a terminal and a script in a pipeline. Almost every rule below exists to serve both without hurting either. When guidance from different sources conflicts, this skill follows clig.dev.

The interface (command names, flags, args, stdout format, exit codes, env vars, config files) is a public contract. Scripts will depend on it, and changing it later breaks them. That is why the workflow designs the interface before writing code.

## Workflow

1. **Sketch the interface first.** Before implementation, write a short spec. Show it to the user if they're around, and keep it in the README or the PR description. It covers:
   - the command tree (`tool noun verb`), with one line per command saying what it does
   - for each command: args, flags (long and short forms, defaults), what goes to stdout, and the exit codes
   - the `--help` text for the top level and the main command, **examples first**
   - which actions are destructive, and how each one is confirmed
2. **Implement with the ecosystem's standard argument parser**, e.g. argparse/click/typer, cobra, clap, commander/oclif, picocli. Don't hand-roll parsing. Parsers give you help, flag ordering, `--`, and typo suggestions for free. Keep the CLI layer thin: parse, call into plain functions, format output. The logic then stays testable and reusable.
3. **Check the result against the checklist** at the end, and run the tool for real: `--help`, a pipe (`tool x | cat`), a failure (`echo $?`), and a cron-like run with `</dev/null`. The last one must fail fast with the flag to pass, not prompt.

**Reviewing an existing CLI** works the other way round. Read the parser setup and the output and error paths. If you can, also run it: `--help`, no args, a pipe, a bad input, `echo $?`. Then walk the checklist and report findings ranked by impact on users and scripts. Put broken pipes, wrong exit codes, hangs in CI and leaked secrets first, and style last. For each finding give the location, the problem and the concrete fix. Remember that its current flags and output are already a contract: for any fix that changes them, propose an additive or deprecation path rather than a silent break.

For anything this file doesn't cover (config precedence details, env-var list, signals, pagers, distribution, analytics, source attributions), read `references/guidelines.md`.

## Structure and naming

- Tool name: short, lowercase, easy to type, not generic (`convert` collides with everything).
- Multi-command tools use `tool noun verb` (`mytool repo create`). Use the same verbs for every noun and the same flag name for the same concept everywhere. Consistency lets users guess commands they've never seen.
- Use kebab-case for commands and flags. Avoid near-synonyms side by side (`update` vs `upgrade`).
- Don't add a catch-all default subcommand, and don't allow prefix abbreviations (`ins` for `install`). Both block you from adding commands later. Explicit aliases are fine.
- Running the tool with no args on a multi-command tool lists the commands. On a single-command tool that needs args, it shows concise help. Never silently run a default action.

## Arguments and flags

- **Prefer flags to positional args.** `--from a --to b` can't be mixed up, and `a b` can. One kind of positional arg is fine, two kinds are suspect, three never. Variadic args of the same kind (`rm a b c`) are fine.
- Every flag has a long form. Short forms go only to frequently used flags, because the single-letter namespace runs out fast.
- Flags work in any order, before or after the subcommand. Users press ↑ and append a flag.
- Give every option that can have a default a good default. The exception is the target of a side effect (environment, account, region, cluster) when one choice is dangerous. Make it required, so a forgotten `--env` can't silently deploy somewhere.
- Every flag you declare does something. A placeholder flag that's parsed but ignored is worse than no flag, because scripts will trust it.
- Use standard names, since users already know them:

  | Flag | Meaning |
  |---|---|
  | `-h, --help` | help, and only help |
  | `--version` | version (`-v` may alias it, or be unused; never verbose) |
  | `-d, --debug` | verbose/debug output |
  | `-q, --quiet` | suppress non-essential output |
  | `-n, --dry-run` | show what would change, change nothing |
  | `-f, --force` | skip confirmations (for scripts) |
  | `--json` / `--plain` | stable machine-readable output |
  | `--no-input` | never prompt; fail with a message instead |
  | `--no-color` | disable color |
  | `-o, --output` | output file |
  | `-a, --all` | all items |

- `-` means stdin or stdout wherever a file path is accepted. `--` ends flag parsing so the rest is passed through.
- **Never accept secrets via flags**, because they leak through `ps` and shell history. Prefer `--token-file path`, stdin, or the OS credential store. A `TOOL_TOKEN` env var is acceptable as a documented convenience, since CI systems inject secrets that way. Don't make it the only route, and never log or echo its value. Env vars leak to child processes, logs and `docker inspect`, so don't pass them on to subprocesses.

## Help

- `tool`, `tool -h`, `tool --help`, `tool help`, `tool sub -h`, `tool sub --help` and `tool help sub` all show help.
- Lead with examples. Users read them far more than anything else. Then give the description, args and flags, with the most common ones first. End with a docs or issues URL.
- If args are missing, print concise help: a one-line description, 1–2 examples, and "Run `tool --help` for more". Don't dump the whole manual.
- On a typo, suggest the right command ("Did you mean `upgrade`?") but don't run it.
- If the tool reads stdin and stdin is an interactive terminal, print help instead of hanging.
- Ship shell completion if the parser can generate it.

Help skeleton:
```
mytool repo create — create a new repository

Examples:
  mytool repo create my-app
  mytool repo create my-app --private --template node

Usage: mytool repo create <name> [flags]

Flags:
  -p, --private          make the repository private
  -t, --template <name>  start from a template (default: none)
  -h, --help             show this help

Docs: https://example.com/docs/repo-create
```

## Output

- **stdout carries the primary output; stderr carries messaging**: progress, warnings, errors, "Doing X... done". Piping and redirecting then do the right thing.
- **Detect a TTY with the platform's isatty**: `sys.stdin.isatty()`, `term.IsTerminal(int(os.Stdin.Fd()))` from `golang.org/x/term`, `process.stdin.isTTY`, `std::io::IsTerminal`. Don't hand-roll a file-mode check. `/dev/null` is a character device, and cron gives jobs `/dev/null` as stdin, so a `ModeCharDevice` test reports "interactive" and the tool prompts into the void.
- **Check per stream whether it's a TTY.** On a TTY, write for humans (color, tables, spinners). When piped, write plain, stable output: no ANSI codes, no spinners, no progress bars.
- Turn color off when the stream isn't a TTY, `NO_COLOR` is set, `TERM=dumb`, or `--no-color` is passed. `FORCE_COLOR` turns it on. Use color sparingly: red for errors, yellow for warnings, green for success.
- Tables: one record per line, a header row, no borders, and no grouping headers. That way `grep` and `wc -l` work.
- `--json` gives full structured data for scripts: your own parsed result (ids, URLs, status), not a raw passthrough of whatever an upstream API returned. The default human output should also lead with the one thing a script most needs, such as the new id. Once released, treat `--json`/`--plain` output as a stable contract. Human output can change. Keep changes additive.
- Say something on success, briefly. Silence looks like a hang. If you changed state, say what changed. If there's an obvious next step, suggest the command.
- Don't hide implicit steps. If `init` would overwrite a config file, or the tool calls the network or touches files the user didn't name, make that visible, or split it into its own command.
- Responsiveness: print something within ~100 ms, and before any network call. Show progress for anything long (current step, spinner or bar, % or ETA). Startup should be under 500 ms.

## Errors and exit codes

- Exit 0 on success and nonzero on failure, with no exceptions. `set -e` scripts depend on this. Give the important failure modes distinct codes and document them.
- Catch expected errors and rewrite them for humans. Say what went wrong, why, and how to fix it. Put the most important line last, where the eye lands:
  ```
  Error: cannot write to report.csv (permission denied)
  The file exists and is read-only.
  Fix: chmod +w report.csv, or pass --output to write elsewhere.
  ```
- No stack traces for anticipated errors. For unexpected ones, show the trace only with `--debug`/`DEBUG=1`, and tell the user where to report a bug.
- Validate all input before doing anything with side effects.
- Always pass a child process's stderr through to the user.

## Prompts and dangerous actions

- Prompt only when stdin is a TTY, and never make a prompt the only way in. Every prompted value also has a flag. With `--no-input`, or when not on a TTY, fail and name the flag to pass. Give prompts a default so Enter continues.
- Match confirmation to danger:
  - **any delete of user data** (even a single note or record): ask y/N on a TTY, and skip with `-f/--force`. Without a TTY and without `--force`, fail and name the flag. A deleted note can't be undone, and the prompt costs one keystroke.
  - **moderate** (directory, remote resource, bulk change): the same, plus `--dry-run`
  - **severe** (delete an app, a database, a server): make the user type the resource's name; scripts pass `--confirm=<name>`
- Watch for non-obvious destruction. Lowering `replicas: 10` to `1` deletes nine things.
- Don't echo passwords as they're typed.
- Ctrl-C exits promptly: print a message right away, limit cleanup with a timeout, and let a second Ctrl-C skip cleanup. Re-running after a failure should resume where it stopped, not start over or corrupt state.

## Config and environment

- Precedence, highest first: flags > env vars > project config > user config > system config.
- Put files under XDG locations: config in `$XDG_CONFIG_HOME/tool` (`~/.config/tool`), data in `~/.local/share/tool`, cache in `~/.cache/tool`.
- Env vars are named `TOOL_SOMETHING`, single-line. Respect the standard ones: `NO_COLOR`, `FORCE_COLOR`, `DEBUG`, `EDITOR`, `PAGER`, `HTTP(S)_PROXY`, `NO_PROXY`, `TMPDIR`, `HOME`, `TERM`, `COLUMNS`.
- Ask before modifying config files that belong to something else.

## Version and docs

- `tool --version` (and `tool version` for multi-command tools) prints the version plus debug-useful context (OS, runtime). Use semver. If the tool calls an API, send the version in the User-Agent.
- Docs live in the terminal (help) and on the web, with the README covering install, uninstall and examples. Man pages are worth considering. If you ship them, also expose them as `tool help <sub>`.

## Checklist

Before calling the CLI done, verify each item:

- [ ] Command tree is consistent: `noun verb`, same verbs, same flag names
- [ ] At most one kind of positional arg per command; everything else is a flag with a long form
- [ ] Every help entry point works, examples come first, and help ends with a docs URL
- [ ] No args → command list or concise help, never an action
- [ ] `--version` works; `-v` doesn't mean verbose
- [ ] Primary output on stdout; everything else on stderr
- [ ] Piped output has no color, spinners or ANSI codes; `NO_COLOR` and `--no-color` are respected
- [ ] `--json` (or `--plain`) exists wherever output is data
- [ ] Exit code is 0 on success and nonzero on failure, verified with `echo $?`
- [ ] Errors say what, why and how to fix; no stack trace without `--debug`
- [ ] Every prompt has a flag equivalent; `--no-input` and non-TTY never hang
- [ ] Every delete confirms on a TTY and is skippable with `--force`; severe ones need `--confirm=<name>`; bulk ones offer `--dry-run`
- [ ] No secrets read from flags; a file, stdin or credential store is available; env is optional and never logged
- [ ] Config and env precedence follow flags > env > project > user > system
