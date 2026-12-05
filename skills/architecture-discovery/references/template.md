# ARCHITECTURE.md template

Use these sections in this order. Drop a section only if it would be empty; don't pad one to fill it. Headings in `<…>` are placeholders.

````markdown
# Architecture

<One paragraph: what the program does, for whom, and its shape in one
sentence: "a single Python process serving HTTP, with a background worker
thread and SQLite storage". Link to the README for usage.>

## Bird's-eye view

<3–8 sentences on the problem and how the system solves it at the highest
level: the main inputs, the main outputs, the one or two ideas the design
rests on. A reader who stops here should still know what kind of system this
is.>

```mermaid
flowchart LR
  <one node per subsystem, plus external systems as differently shaped nodes;
   edges labelled with what flows across them>
```

## Codemap

<One subsection per subsystem, in the order a reader would meet them
(entry points first, storage last). For each:>

### `<path/>` — <name>

<What it's for in 1–3 sentences. Its main types/modules by name. What it
depends on and what depends on it. Anything surprising.>

**Boundary:** <what crosses in and out, e.g. "only `LinkService` is used
from outside; nothing here imports `api/`">.

## Key flows

<2–4 flows. For each: a short paragraph, then a sequence diagram.>

### <Flow name>

<Entry point, what happens, where it can branch, what's deferred.>

```mermaid
sequenceDiagram
  <participants = modules/systems; messages = calls, labelled briefly>
```

## Invariants

<Bullet list. Each: the rule, why it matters, and where it's enforced
(path and symbol), or "by convention only". Only rules verified in code.>

- **<Rule>.** <Why.> Enforced in `<path>` (`<symbol>`).

## Cross-cutting concerns

<Short paragraphs, only those that apply: configuration, error handling,
logging/observability, concurrency model, persistence and migrations,
security boundaries (auth, input validation), testing layout, build and
deploy.>

## Key decisions

<Usually 3–7 bullets. Each is one decision a newcomer might otherwise undo,
written as "X instead of Y" plus the reason. Final state only: no dates, no
commit hashes, no fixes, no "first A, then B, then C". Test each entry: if
a newcomer reverted it, would something important break or come back? If
not, drop it. Skip anything Invariants already says. Name a commit only when
the reason is written down nowhere else. Coupling across subsystem
boundaries, if the history shows it, gets one line at the end.>

- **<X> instead of <Y>**, because <reason>.

## Unknowns

<Anything you couldn't verify, briefly. Omit the section if there's none.>
````

## Diagram notes

- Mermaid renders on GitHub, GitLab and most editors, and agents can read it as text.
- `flowchart LR` for structure, `sequenceDiagram` for flows. Avoid class diagrams: they restate the code and go stale.
- Node labels use the names from the codemap so diagram and prose link up.
- Keep each diagram to about 12 nodes. If it needs more, the slice is too fine; group nodes.
- Show external systems (database, queue, third-party API) with a distinct shape, e.g. `db[(SQLite)]`, `ext([Stripe API])`.
- Quote labels that contain punctuation: `A -->|"POST /links"| B`.
