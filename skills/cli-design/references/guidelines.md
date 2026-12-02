# CLI design guidelines: merged research notes

Full rule set behind SKILL.md, tagged by source. Sources:
- **TW**: Thoughtworks, "Elevate developer experiences with CLI design guidelines" (2023)
- **12F**: Jeff Dickey, "12 Factor CLI Apps" (2018)
- **HK**: Heroku CLI Style Guide (updated 2025)
- **LO**: Kevin Deisz, "Exploring CLI Best Practices" (Localytics, 2016)
- **EG**: Emily Goldfein, "Designing CLI Tools" (2018)
- **AT**: Amodu Temitope, "UX for Command Line Tools" (2017)
- **CLIG**: clig.dev, Command Line Interface Guidelines (not linked by TW; added on purpose)

Scope: designing a new CLI, language-agnostic.

## Conflicts and how they're resolved

Rule: **when sources conflict, clig.dev wins.** Where clig.dev is silent, the most specific other source applies.

| Topic | Positions | Resolution (CLIG unless noted) |
|---|---|---|
| Command structure | TW, CLIG: `tool noun verb`. HK: `topic:command` (colons). EG: verb-noun | `tool noun verb` with spaces. Either order is fine if it's consistent; noun-verb is more common |
| `-v` | TW: verbose. LO, 12F: version. CLIG: ambiguous | `--version`; `-v` means version or nothing. Use `-d/--debug` for verbose output |
| Warnings stream | TW: info and warnings to stdout. Others: stderr | stdout = primary output; stderr = messaging (warnings, errors, progress) |
| Man pages | 12F: skip. CLIG: consider them | Consider man pages; also expose them as `tool help <sub>` |
| Secrets in env vars | CLIG: never. Common practice: token env vars | **User override of CLIG:** never via flags. Prefer a file (`--token-file`), stdin, or a credential store. A `TOOL_TOKEN` env var is allowed as a documented convenience (CI), not the only route; never log it or pass it to children |
| Confirming a single delete | CLIG: deleting one file is "mild", so confirmation is optional | **User override of CLIG:** any delete of user data confirms on a TTY, and `--force` skips it |
| `tool help` vs a resource named "help" | 12F only | 12F: treat `sub help` as help only if it would otherwise be an invalid-arg error |
| Listing | HK only: topic root lists, no `*:list` | Not adopted; follow the noun-verb scheme consistently |

## Guidelines (deduplicated)

### Naming and structure
- Tool name: short, lowercase, easy to type, not generic (CLIG, AT).
- Follow existing conventions and well-known tools; deviation surprises users (TW, AT, CLIG). Standard long/short pairs come from the GNU option table: https://www.gnu.org/prep/standards/html_node/Option-Table.html (LO).
- Commands and flags in kebab-case (TW, HK).
- One consistent structure across all subcommands: same verbs for every noun, same flag names for the same concepts, similar output (TW, CLIG, EG).
- Avoid near-synonym commands (`update` vs `upgrade`) (CLIG).
- No catch-all default subcommand and no prefix abbreviations; explicit stable aliases are fine (CLIG).
- No args on a multi-command CLI lists the commands; no args on a single-command CLI shows help. Don't run a default action (12F, CLIG).

### Arguments and flags
- Prefer flags to positional args (TW, HK, 12F, LO, CLIG).
- One positional type is fine, two are suspect, three never. Variadic args of the same type (`rm a b c`) are fine (TW, 12F).
- Every flag has a long form; short aliases only for frequent flags (TW, LO, CLIG).
- Flags work in any order and before or after the subcommand (TW, LO, CLIG).
- Every option that can have a default has one, and it's right for most users (TW, LO, CLIG).
- Standard flags: `-h/--help` (help only), `--version` (`-v` = version or unused), `-d/--debug`, `-q/--quiet`, `-n/--dry-run`, `-f/--force`, `--json`, `--plain`, `--no-input`, `--no-color`, `-o/--output`, `-a/--all` (CLIG, LO, TW).
- `-` means stdin/stdout for file arguments (CLIG).
- `--` stops flag parsing, for pass-through commands (12F).
- Optional flag values use a word such as `none`, not an empty string (CLIG).
- Let users name input files and dirs explicitly; don't depend on the cwd (LO).
- Never take secrets via flags (`ps` and shell history leak them). Prefer a file, stdin, or a credential store. An env var is an allowed convenience, but it leaks to child processes, logs and `docker inspect` (CLIG, relaxed by user decision).

### Help and docs
- `tool`, `tool -h`, `tool --help`, `tool help`, `tool sub -h`, `tool sub --help` all show help. `-h` works appended to anything (12F, LO, CLIG).
- Help contents: description, args, flags, and **examples of common usage first**. Examples are the most-read part of help (TW, 12F, CLIG).
- Concise help when required args are missing: description, 1–2 examples, a pointer to `--help` (CLIG).
- Top-level help includes a support or docs URL (CLIG).
- Descriptions fit 80 columns. HK style: lowercase, no trailing period (HK).
- Did-you-mean suggestions for typos; never auto-run the guess (CLIG, AT).
- If the tool expects piped stdin but stdin is a TTY, print help and exit; don't hang (CLIG).
- Ship shell completion (12F).
- README covers: what the tool does, dependencies, install, uninstall, contributing, feedback channel (AT, CLIG).
- Docs on the web (searchable, deep-linked per subcommand) and in the terminal. Consider man pages, also reachable as `tool help <sub>` (CLIG).

### Version
- `tool --version`, plus `tool version` on multi-command CLIs. `-v` may alias version; never use it for verbose (CLIG, 12F).
- Version output includes debug-useful extras (platform, runtime) (12F).
- Semver; send the version as the User-Agent to any API (LO, 12F).

### Output
- stdout = primary output/data; stderr = everything else (all sources).
- Detect TTY **per stream**. Human formatting for a TTY; plain, stable output when piped (12F, CLIG).
- Color off when: the stream isn't a TTY, `NO_COLOR` is set and non-empty, `TERM=dumb`, `--no-color`, or optionally `TOOL_NO_COLOR`. `FORCE_COLOR` forces it on (12F, CLIG, HK).
- Color sparingly: red = error, yellow = warning, green = success. A couple of colors plus dim/bold (EG, AT, HK, CLIG).
- No spinners or progress bars when not a TTY (12F, CLIG).
- Tables: one record per row, every row self-contained, no borders, no group headers, a header row. Grep and `wc -l` must give useful results (12F, HK).
- Table flags as needed: `--no-headers`, `--columns a,b`, `--sort`, `--no-truncate`; truncate to terminal width by default (12F).
- `--json` for full structured data (arrays of objects); `--plain`/csv for awk/cut (HK, 12F, CLIG).
- Say something on success, briefly. Silence looks like a hang (CLIG).
- State changes are announced; current state is viewable (`git status`-style); suggest the next command (CLIG).
- Action pattern (HK): `Doing thing... done` on stderr.
- Make boundary crossings explicit: network calls, and files not passed as args (CLIG).
- No hidden implicit steps, e.g. an `init` that silently overwrites config. Announce them or split the command (TW).
- Developer and debug info only in verbose/`DEBUG` mode; no log-level prefixes on normal stderr (CLIG, 12F).
- Pager for long output only when stdout is a TTY: `$PAGER` or `less -FIRX` (CLIG).
- After GA, don't break stdout or inputs. Additive changes only; deprecate with in-app warnings. Human output may change; scripts use `--json`/`--plain` (HK, CLIG).

### Errors
- Exit 0 iff success; nonzero iff error. Map distinct codes to important failure modes (TW, LO, CLIG).
- Error format: code, title, description, how to fix, URL (12F). Example:
  ```
  Error: EACCES - cannot write report.csv
  The file exists and is read-only.
  Fix: chmod +w report.csv, or pass --output to write elsewhere.
  Docs: https://example.com/docs/errors#eacces
  ```
- Catch expected errors and rewrite them for humans. No stack traces for anticipated errors; route errors through one central handler (LO, CLIG).
- Unexpected errors: traceback plus bug-report instructions; full debug via `DEBUG`. Optionally write a log file with timestamps, no ANSI codes, rotated (12F, CLIG).
- Group repeated errors; put the most important line last (CLIG).
- Validate input early, before side effects (CLIG).
- Always surface child-process stderr (12F).

### Interactivity and safety
- Prompt only if stdin is a TTY; never require a prompt. Every prompt has a flag equivalent. `--no-input` disables all prompts and errors with the flag to pass (TW, HK, 12F, CLIG).
- Prompts have defaults so Enter continues (TW).
- Confirm destructive actions; `-f/--force` skips confirmation in scripts (TW, CLIG). Levels (CLIG):
  - mild (delete a file): optional per CLIG; overridden by user: any delete of user data confirms, `--force` skips
  - moderate (dir, remote resource, bulk change): confirm, and offer `--dry-run`
  - severe (delete an app or server): type the resource name; scriptable via `--confirm=<name>`
  - watch for non-obvious destruction (e.g. lowering a count deletes things)
- Offer `--dry-run` for side-effecting commands (LO, CLIG).
- Don't echo passwords (CLIG).
- Ctrl-C exits fast: message first, cleanup with a timeout; a second Ctrl-C skips cleanup. Crash-only design (CLIG).

### Responsiveness and robustness
- Startup: <100 ms ideal, 100–500 ms target, >2 s is unacceptable. Measure with `time tool` (12F, CLIG).
- Print something within 100 ms, and before network calls (CLIG).
- Progress for long tasks: current step, spinner or bar, percentage or ETA. OS notification when a very long task finishes (TW, 12F, AT, CLIG).
- Parallel output must not interleave; on error, print logs that the progress UI hid (CLIG).
- Resumable: re-running after a failure continues from where it stopped (LO, CLIG).
- Configurable network timeouts with sane defaults (CLIG).

### Configuration and environment
- Precedence: flags > env vars > project config > user config > system config (CLIG).
- XDG: config `$XDG_CONFIG_HOME/tool` (~/.config/tool), data ~/.local/share/tool, cache ~/.cache/tool. On macOS, cache goes in ~/Library/Caches/tool; on Windows, `%LOCALAPPDATA%\tool` (12F, CLIG).
- Honor `NO_COLOR`, `FORCE_COLOR`, `DEBUG`, `EDITOR`, `PAGER`, `HTTP(S)_PROXY`/`NO_PROXY`, `TMPDIR`, `HOME`, `TERM`, `COLUMNS`/`LINES` (CLIG).
- Env var names: UPPER_SNAKE, prefixed with the tool name; single-line values (CLIG).
- Modifying someone else's config needs consent; prefer a new file over appending, and mark appended blocks (CLIG).

### Code structure and distribution
- Use an argument-parsing library; don't hand-roll (CLIG).
- Keep the CLI layer thin; logic lives in testable modules (LO).
- Single binary or native package; easy uninstall (CLIG).
- No telemetry without consent; prefer opt-in (CLIG).

## Dropped as out of scope
- Open-source and contribution advice (12F #10): project governance, not CLI design.
- HK's Node dependency rules and oclif/cli-ux helpers: language-specific.
- Library recommendations (Chalk, fatih/color, tqdm, inquirer, ...): language-specific.
