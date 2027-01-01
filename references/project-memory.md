# Project Memory — Active Issues

How every project keeps its open threads alive across sessions, so neither an assistant
nor the user has to re-explain "what I'm currently working on" each time. The
convention is deliberately lean: distill, don't accumulate.

## The loop

| Stage | What happens | Trigger |
| --- | --- | --- |
| Capture | When a durable open thread surfaces (a live bug, a blocker, an in-flight investigation), the working assistant edits the project's `## Active Issues` block directly. Context/doc edits land on `main`, so the entry survives even if the worktree is later discarded. | live, during the session |
| Distill | `/wrap` reconciles each touched project's Active Issues: add new threads, remove resolved ones, update statuses, dedup, and migrate any resolved-with-lesson item to Technical notes / `references/gotchas.md`. | `/wrap` |
| Auto-load | Active Issues lives inside `context.md`, which assistants read before doing anything, so it loads next session for free. | session start |

A secondary reconcile runs at `consolidate_worktrees` (Phase 6) when parallel
worktrees converge: dedup and drop anything the merge resolved.

## Every context.md opens with its routing banner

New project: start from `.claude/templates/context-template.md`.

The first thing in `projects/<name>/context.md`, above everything else, names the
assistant that owns the project and says to morph before working:

```markdown
> **Route here first.** <domain> is **<assistant>**'s; <other domain> is
> **<assistant>**'s. A <project> task means morphing to one of them — the medium
> of the deliverable is not its domain.
```

An `## Ownership` section further down does **not** do this job. Sessions skip past
it, because the morph decision is made at message 1 and that section sits below the
fold behind `## Active Issues`. Ownership has to be the first thing read, phrased as an
instruction, or it is documentation rather than routing.

Where a session must ALSO route on medium — a marketing asset, a research brief —
say so explicitly in the banner; the recurring failure is reading an asset request
as a generic creative job rather than as work belonging to the project's owner.

## A standing direction lands in context.md, even when a sub-doc also holds it

When the user rules on what a project IS (its positioning, its audience, a product
line it will not cross), write the ruling into `projects/<name>/context.md` near
the top, in the same edit that records it anywhere else. A narrower doc (an
application canon, a brand sheet) can carry the detail, but context.md is the only
file every session on the project loads, and a description there that contradicts
the ruling wins by default. A ruling recorded only in
a sub-doc gets contradicted by every later draft that starts from context.md.

## The Active Issues section

Lives near the top of each `projects/<name>/context.md` (after Current Stage,
before deep technical sections). It is a WORKING SET, not a log — resolved
entries are deleted, never retained. If it grows past ~8-10 live entries, that
signals real work backing up, not a formatting problem.

Parked issues go to `projects/<name>/backlog.md`, in the same entry format. Read it
when you pick the next task. An entry that waits on the user or a reply, or is blocked,
in progress or being measured, stays in Active Issues.

Format:

    ## Active Issues

    Open threads only — current bugs, blockers, and in-flight work. Not a log:
    resolved issues are deleted; if a resolution leaves a durable lesson, migrate
    that lesson to Technical notes / references/gotchas and remove the entry here.
    Convention: references/project-memory.md

    - **[OPEN] <short title>** — <one line: what's wrong / what's needed>. <pointer: file, branch, or port>. (since YYYY-MM-DD)
    - **[BLOCKED] <short title>** — <what it's waiting on>. (since YYYY-MM-DD)
    - **[IN PROGRESS] <short title>** — <worktree / who is on it>. (since YYYY-MM-DD)

**Record the FIXTURE a bug was seen on, and never generalise from one.** An entry
that states a cause ("the gate can never pass, 8/8 rolls") outlives the conditions
it was measured under and then blocks the real diagnosis, because a later session
reads it as settled fact and hunts the wrong mechanism. Write what you
OBSERVED and where ("on a 40-row import asking for 80, the page showed 50"), not what
you concluded it means — the observation stays true when the conclusion does not.

Statuses (the only three):

- `OPEN` — a known problem nobody is currently on.
- `IN PROGRESS` — actively being worked, usually in a named worktree.
- `BLOCKED` — cannot proceed until a stated precondition is met.

There is no lingering `RESOLVED`. Resolved means the entry is removed.

**Title the OWED ACTION and its trigger date, never a waiting-state.** "awaiting their
reply", "pending review", "blocked on their response" all describe something the
outside world can change without touching the repo, so they are wrong the moment it
does. "Follow up on the 24th with two or three concrete slots" stays true until somebody
does it. When the entry genuinely is a wait, `BLOCKED`
plus the stated precondition already carries that — the title still names what happens
when the precondition clears.

## The boundary (what goes where)

| Home | Holds | Lifespan |
| --- | --- | --- |
| Active Issues (this convention) | What is broken / blocked / in-flight right now | Transient — entries get removed |
| Technical notes (in `context.md`) | How the code works; permanent invariants and gotchas | Permanent |
| `decisions/log.md` | One-time directional choices | Permanent, append-only |
| Next Steps (where present) | Planned roadmap work | Until done |

Migration rule: when an Active Issue resolves AND leaves a lasting lesson, move
the lesson to Technical notes or `references/gotchas.md` and delete the Active
Issue. Resolved with no lasting lesson is simply deleted. Active Issues are
problems; Next Steps are plans — do not duplicate roadmap items here.

## Who maintains it

- Any assistant working a project: capture durable open threads live as they
  surface; flip a status when it changes; remove an entry the moment it resolves.
- `/wrap`: the per-session reconcile + prune (see the `wrap` skill).
- `consolidate_worktrees`: the post-merge dedup (Phase 6).
