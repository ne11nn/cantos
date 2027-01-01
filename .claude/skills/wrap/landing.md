# Landing a session's worktree

Read this from `/wrap` when the session used a git worktree. Steps 1 to 4 run in both modes. Steps 5 and 6 run only on `/wrap full`.

Touch only this session's worktree and branch. `workflows/pylon/consolidate_worktrees.md` owns merging several branches at once. Use absolute paths and `git -C <worktree>`. If the repo has no remote, compare with local `main` wherever a step says `origin/main`, and skip the pushes.

## 1. Commit the work

`git -C <worktree> status`, then commit every intended change by explicit path. Leave scratch uncommitted: test screenshots, build caches, temporary files. If something looks unfinished or you cannot identify it, show it to the user and do not commit it blind.

## 2. Check that the branch is yours

`git -C <worktree> fetch -q origin main && git -C <worktree> log --oneline origin/main..HEAD`

Each commit must be this session's own. Compare with `origin/main`, not with local `main`, which may have diverged and make a clean branch look mixed. If the branch carries another session's commits, report it as BLOCKED and stop here. Do not push or merge it without the user's yes (`.assistants/cantos/cantos.md` → Pre-Maintenance Gate).

## 3. Test that it is ready

Run the project's own checks from the worktree, against a fresh production build and not a live dev server:

- The checks in `projects/<name>/context.md`: types, lint, tests, production build.
- If system files changed: the worktree's own `tools/cantos/system_health_check.py`, with no new FAIL. Failures that come from the branch's old registry do not count.
- If the UI changed: start the built app, open each changed surface once in a browser and look at a screenshot.
- If the project has no tests: the build passes, the app starts, and the changed surfaces render. Name that gap in the report.

Fix a failure and run the test again. If you cannot fix it this session, push the branch and report it NOT READY with the exact output. A failing branch is never merged and never called ready.

## 4. Push, and leave a note if the merge needs one

`git -C <worktree> push -u origin <branch>`, then confirm that `git -C <worktree> status -sb` shows no `[ahead N]`.

**Merge note, `/wrap` only.** Write `docs/merge-notes/<branch>.md` when the merge needs something that the diff does not show: files shared with other live branches, a required order, migrations, env or config, commands to run after the merge, known conflicts and how to resolve them. Commit it on `main`, not on the feature branch. A branch with no note means nothing special, not an unfinished wrap. `/wrap full` writes none.

**`/wrap` ends here.** Commit the wrap's document edits (see "Where the document commits go"), then report the branch as ready, NOT READY or BLOCKED, with the reason and the command that lands it.

## 5. Merge (`/wrap full`)

**Live sites first.** If a merge to `main` deploys the project, the merge is a deploy. Without the user's yes in this session, stop after step 4 and say what waits.

1. `git -C <worktree> rebase origin/main`. Do not push the rebased branch to its old name, because that needs a force-push. Resolve a conflict that touches only this session's files. If a conflict touches another session's work, abort the rebase and report BLOCKED.
2. If the rebase brought in anything, run step 3 again.
3. Land it by the route that fits:
   - **Local `main` holds no unpushed commits from other sessions** (`git log --oneline origin/main..main`) and you may run git in the main checkout: `git merge --no-ff <branch>` there, then push.
   - **Local `main` holds other sessions' unpushed commits, or this session is isolated to its worktree:** do not push local `main`, because that publishes their work. Fetch again. If `git -C <worktree> log --oneline HEAD..origin/main` is empty, run `git -C <worktree> push origin HEAD:main`. This fast-forward publishes only your commits. If someone pushed in between, rebase and test again.
   - **This session also has its own unpushed commits on that local `main`:** `git worktree add <path> -b land-<branch>-<date> origin/main`, cherry-pick those commits, `git merge --no-ff <branch>`, and `git push origin HEAD:main`. The copies drop out when local `main` is rebased later.
4. Confirm with `git ls-remote --heads origin main`. If an earlier `/wrap` left a merge note for this branch, move it to `archives/merge-notes/` in the wrap commit.

## 6. Clean up (`/wrap full`)

1. **Prove that no scheduled job runs from the worktree.** Search for the worktree's folder name in `tools/cantos/scheduled_tick.py` of the main checkout, in `crontab -l`, and on a Mac in `~/Library/LaunchAgents/`. If a job uses it, first point the job at a locked, detached checkout (`git worktree add --detach <path> origin/main`, `git worktree lock --reason "..." <path>`) and test the job from there.
2. Remove the worktree and branch. If the harness created the worktree with a tool of its own (`EnterWorktree` in Claude Code), leave through its matching exit tool. Otherwise run `git worktree remove <path>` and then `git branch -d <branch>` from `main`. `-d` can refuse after a rebase. Then run `git cherry origin/main <branch>`: if no line starts with `+`, every commit is already on `origin/main`, so tell the user that the branch is safe to delete by hand. The template's git hook blocks a forced branch delete on purpose. Never touch a locked worktree or one that another session owns.

## 7. What the report needs

The mode, the branch, and one line for each readiness check with its result. For `/wrap`: ready, NOT READY or BLOCKED, and the command that lands it. For `/wrap full`: the merge commit, and whether anything was deployed or waits for the user's yes. Uncommitted work or an unpushed branch is an unfinished wrap in both modes. On `/wrap full`, a passing branch that is not merged is unfinished too, unless it waits for that yes.

## Where the document commits go

The wrap's document edits, the session record and a merge note belong on `main`, not on the feature branch. Some harnesses refuse git in the main checkout from an isolated session. Use the first of these that applies, and run `session_log.py` in the tree where you make this commit.

1. **`/wrap full`:** after step 5, run `git fetch origin` and `git -C <worktree> merge --ff-only origin/main`, because a `--no-ff` merge commit is not on the feature branch yet. Commit the document edits there and push `HEAD:main` again, before the clean-up in step 6.
2. **The harness created the worktree and can leave it while keeping it on disk** (`ExitWorktree` with `action: "keep"` in Claude Code): finish and push the feature branch, then leave. The session returns to the main checkout with full git access.
3. **Otherwise**, make a worktree for the documents: `git worktree add <path>/wrap-docs -b wrap-docs-<YYYY-MM-DD> origin/main`. Commit there, then `git push origin HEAD:main`, so that the edits do not wait on an unmerged branch. Finish the feature branch first, because some harnesses tie git access to one worktree at a time.

A feature branch can be far behind `main`. Edit shared documents in the tree you commit them from, not in the old copy on the branch.

Before you treat a leftover branch as unlanded work, run `git merge-base --is-ancestor <branch> origin/main`. Success means that `main` already contains it. A branch behind `main` and a branch ahead of it look the same in a diff.
