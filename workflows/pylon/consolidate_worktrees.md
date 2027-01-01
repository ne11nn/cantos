# consolidate_worktrees

**Owner:** pylon · **Accessible by:** all

Merges every active worktree branch into `main` without losing a feature, then commits and pushes, so that the repo ends clean. Use it when the user wants parallel work brought together and a fresh start.

At the end, `main` holds everything, `git status --short` is empty, the merged worktree folders are gone, `origin/main` is up to date, and the finished build runs on the project's main port.

---

## Scope (Non-Negotiable)

Run the repo-wide version **only** when the user asks for everything to be merged. The user may run several sessions at once, so the repo can hold worktrees and uncommitted work that belong to others.

- **For your own branch only, use `/wrap full`** (`.claude/skills/wrap/landing.md`), not this workflow.
- Outside a repo-wide run, never merge, rebase, prune or commit another session's work. Name it in the report and leave it.
- **A production deploy is not part of this workflow.** If the user asks for it in the same message, take the commands and checks from the project's `context.md`. Check production before and after. If a push to `main` deploys a live site, get the user's yes first.

pylon's Pre-Task Gate does not apply, because this workflow works on existing worktrees from the main checkout.

---

## Inputs

| Input | Required | Description |
| --- | --- | --- |
| `REPO_ROOT` | Yes | Absolute path of the main checkout |
| `PROJECT_DEV_PATH` | For UI | The folder that runs the dev server, for example `projects/<name>/site` |
| `PROJECT_DEV_PORT` | For UI | The project's main port (`.assistants/pylon/pylon.md` → Localhost Ports) |

---

## Phase 1 — Survey

1. **Main and worktrees.**
   ```bash
   git -C $REPO_ROOT fetch origin
   git -C $REPO_ROOT worktree list
   git -C $REPO_ROOT status --short
   git -C $REPO_ROOT log --oneline --decorate --graph -20
   ```
   Record main's own uncommitted changes now. Step 18 needs them.

2. **Each worktree.**
   ```bash
   git -C <worktree> status --short
   git -C <worktree> log --oneline origin/main..HEAD
   git -C <worktree> diff --stat origin/main...HEAD
   ```
   Sort them: commits and no loose work, loose work only, or nothing.

3. **Merge notes.** Read `docs/merge-notes/` if it exists. `/wrap` writes a note when a merge needs something that the diff does not show, such as an order, a migration or a setting. Follow a stated order. A branch without a note is not proof that it is finished. A note that calls another branch "superseded" is a claim to test (`references/worktree-merge-cases.md`).

4. **Order.** Compare the file lists. Merge branches that share no files first, then the ones that overlap.

5. **Shared files.** For each file that two or more branches touch, compare the branches with **each other**, not only with `main`:
   ```bash
   git -C $REPO_ROOT show <branch>:<path>
   ```
   A branch can hold the version from before another branch's fix. Git merges both without a conflict, and the fix is lost. Decide which version is right before you merge.

---

## Phase 2 — Unfinished work

6. **Ask about loose work.** Show the user each worktree that has only uncommitted changes, with what it seems to be. Offer: commit and merge it, leave it, or discard it. Do not guess. It can be debug code or a feature that is almost done.

7. **Check that each branch is finished.** A session that is still in a review loop commits after each round, so its tree looks clean. Signs of unfinished work are a top commit that starts with `wip:`, debug logging, or an open item in a plan or a review file. Ask before you merge it.

---

## Phase 3 — Merge

Do steps 8 to 11 for each branch, in order.

- Use `git -C <path>` in every command.
- Read the whole output of `git merge`, and confirm the result with `git log --oneline -1` and `git diff --name-only --diff-filter=U`.
- If another session holds the main checkout, merge in a separate detached worktree (`references/worktree-merge-cases.md` → Another session holds the main checkout).
- For a rebase conflict, a moved file or a branch that is far behind, look up the symptom in `references/worktree-merge-cases.md`.

8. **Rebase in the branch's own worktree:** `git -C <worktree> rebase main`. A direct merge of an old branch can replace newer code on `main` without a conflict. Resolve each conflict after you read both sides. If the branch has many commits on the same lines, combine them first, so each conflict appears once:
   ```bash
   git -C <worktree> reset --soft $(git -C <worktree> merge-base main HEAD)
   git -C <worktree> commit -m "feat: <scope> (squashed)"
   ```

9. **Check that both sides survived.** Search for one marker of the branch's feature and one of each earlier change on `main` in the same files. If one is missing, find out why before you go on.

10. **Merge:** `git -C $REPO_ROOT merge --no-ff <branch> -m "Merge <branch>: <scope>"`.

11. **Check `main` the same way.** If a marker is gone and nothing is pushed, confirm that `HEAD` is your merge and that no other session has staged work, then undo it with `git -C $REPO_ROOT reset --merge HEAD^1`. If it is pushed, use `git revert -m 1 <merge>`. Never continue after a silent loss.

---

## Phase 4 — Verify

The promise is "nothing new is broken". A failure that `main` already had goes in the report.

12. **Build checks.** Run `npm ci` if the lockfile changed, then the typecheck, the tests and the production build. Stop a live dev server in the same folder before you build. Use `git blame` to see if an error is new. Two traps:
    - A test that fails only after the merge may describe behavior that another branch replaced on purpose. Run it on its own branch first. Then decide which behavior is right.
    - `.env.local` is ignored by git, so copy it into a new worktree before any test that calls an API.

13. **Browser check** for UI. Load the app headless, assert zero failed requests, and try at least one visible sign of each merged feature with a real click or key (`references/browser-testing.md`).

14. **Remove development-only parts.** Variant pickers, debug overlays and test switches often arrive with a branch. Search the merged files for `dev-only`, `TODO`, `switcher` and `sample`. Then make the approved variant the **default**, and check it in a fresh browser with no saved state and no query string. Otherwise production shows the old version while every test passes.

15. **Registry.** If the merge touched `registry/index.md`, run `python3 tools/cantos/system_health_check.py`. Git can merge two rows for one tool without a conflict.

Commit any repair as one commit: `fix(<project>): clean up after merging <N> branches`.

---

## Phase 5 — Prune

16. **Worktree folders.** `git -C $REPO_ROOT worktree remove <path>` for each merged one. If it refuses, look at what is there first. Then look for folders in the worktree root that `git worktree list` does not know, and check them before you delete them.

17. **Branches stay** unless the user asked for a clean slate. They cost nothing, and `--no-ff` already keeps their commits. With that yes, use `git branch -d <branch>`. If it refuses because of the remote copy, confirm that the work is on `origin/main`, run `git branch --unset-upstream <branch>`, and try again. If it still refuses, the branch is not merged, so keep it and report it. `tools/cantos/git_cleanup.sh --dry-run` lists what is safe to retire.

---

## Phase 6 — Finish

18. **Commit the rest of `main`.** First clean the merged project's `## Active Issues` (`references/project-memory.md`). Then commit what you recorded in step 1, in groups by purpose and by explicit path. Ask about anything that you cannot explain. Move read merge notes to `archives/merge-notes/`.

19. **Push:** `git -C $REPO_ROOT push origin main`. Both of these must be empty before you report done: `git status --short` and `git log origin/main..main`.

20. **Ports.** Stop the servers of the removed worktrees by PID. Then make sure that the main port serves the merged build. Check for a string that only this build has, because another app on the port also answers 200. Restart the main server if needed, and never leave it stopped.

21. **Clean up.** Close the browser sessions that you opened, and delete test screenshots.

22. **Report.** The merge order, the decisions about unfinished work, what you checked and what you saw, old problems that you left, and the branches and worktrees that remain.
