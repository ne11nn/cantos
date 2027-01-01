# Archive a Completed Project

Move a finished/submitted project from `projects/<name>/` to `archives/<name>/` and route every live reference, without entangling concurrent sessions. Owner: cantos (shared — any assistant runs it on a project it owns). Trigger: the user says a project is "done / submitted / archive it." `CLAUDE.md` says never to delete, so move it.

## Step 0 — Check for secrets and size (Non-Negotiable)

Do this before any `git mv` or `git add`. On a shared `main`, another session can push your commit before you can correct it.

1. **Secrets.** `archives/` is tracked. A project folder can hold ignored keys (`.env.local`, `credentials.json`, a `data/` folder with tokens), and an ignore rule that names the old path does not protect the new one. Look for them, then check what git would take:
   ```bash
   find projects/<name> -type f \( -name '.env*' ! -name '*.example' -o -name 'credentials*' -o -name '*.pem' \)
   python3 tools/cantos/system_health_check.py      # the secrets check fails on a tracked key
   ```
2. **Size.** GitHub rejects any file over 100 MB, and the whole push fails:
   ```bash
   find projects/<name> -type f -size +100M -not -path '*/node_modules/*'
   ```
   If there are any, move the source to `archives/` and the large files to a folder outside the repo, with a README that says what is where. Drop output that a command can make again (`node_modules`, `.next`, `.venv`).
3. **An older archive.** Look in `archives/` for a copy of this project. If it has its own `.gitignore`, respect what it leaves out.

## Step 1 — Confirm the project is genuinely done

- Read `projects/<name>/context.md` Status. Confirm it reads complete/submitted/shipped, not mid-flight.
- If there is any doubt, ask the user before moving. The move itself is reversible; re-routing pointers is work you don't want to redo on a false alarm.

## Step 2 — Map every reference before moving

Run from repo root (swap in the project's name and a keyword):

```
grep -rniE "<keyword>" . --include="*.md" -l | grep -vE "projects/<name>/|node_modules|\.git/"
grep -rn "projects/<name>" . --exclude-dir=.git --exclude-dir=node_modules | grep -vE "^\./projects/<name>/"
```

Classify each hit:

- **Live operational pointers — must update:** the owning assistant's brain file (Active Projects table; for pylon also the Localhost Ports table), and any "Owned projects" column in `registry/index.md`.
- **Historical / frozen records — leave untouched:** `decisions/log.md` entries (append-only), `references/gotchas.md` and workflow "Seen in:" provenance notes (still-valid general lessons), plans and specs in `docs/`, `logs/` runtime captures, and the project's own internal docs (they move with it; their relative paths stay valid).

## Step 3 — Check for concurrent-session contention (Non-Negotiable)

Run `git status` before editing any shared file. If `decisions/log.md`, `registry/index.md`, or a brain file you would touch already shows uncommitted edits from a parallel session:

- Do NOT `git add` that whole file — you would sweep up or fragment the other session's work.
- Append-only shared files (`decisions/log.md`): put your rationale in the COMMIT MESSAGE instead of appending an entry — a tail append sits in the same diff hunk as theirs and cannot be staged alone.
- Multi-section files (`registry/index.md`) where your edit is in a different region than theirs: edit, then `git add -p <file>` to stage ONLY your hunk.
- Never resolve the entanglement by committing their lines. Surface it in your report.

## Step 4 — Move the project

```
git mv projects/<name> archives/<name>
```

- `git mv` on the directory renames all tracked files and relocates untracked ones (`node_modules`, `dist`, `.vercel`) on disk in one rename.
- If a similarly named archive already exists (e.g. an older `archives/<name>-v1`), keep it and give the current build a distinct name.
- Verify: new path populated, old path gone, tracked-file count matches the pre-move count.

## Step 5 — Route the live pointers

- Owning brain file: remove the project's row from the Active Projects table. If the owning assistant tracks a per-project resource (e.g. pylon's Localhost Ports table), also remove that row and note the freed resource in the table's parenthetical so a future project can claim it.
- `registry/index.md`: drop the project from any "Owned projects" column where it appears.
- Add an `ARCHIVED <date>` banner to the top of the moved `archives/<name>/context.md` Status — record the move, owner, freed resources, and that the doc's internal relative paths still resolve.

## Step 6 — Commit selectively

- Stage ONLY the files this archival touched: the rename, the brain file, the moved `context.md`, and (surgically, per Step 3) your registry hunk.
- Verify with `git diff --cached --name-only` that no concurrent-session file leaked.
- The commit message carries the full decision record: what moved, what was routed, what was left untouched and why, and any contention hand-off. Push only when the user asks.

## Step 7 — Flag runtime leftovers

- A dev server may still hold the freed port. Do not stop an `n000` server yourself. Tell the user and offer to stop it.

## Step 8 — Close with the health check

Your own list of places where an old path is acceptable can excuse a broken pointer, so let the script decide.

1. Run `python3 tools/cantos/system_health_check.py` after the move and the re-routing.
2. Fix every dead reference that this move caused, in whatever folder it is.
3. Run it again until nothing from this move is left. Report older dead references to the user.
