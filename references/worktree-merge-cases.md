# Worktree Merge Cases

Lookups for `workflows/pylon/consolidate_worktrees.md` and for `.claude/skills/wrap/landing.md`. Search by symptom and read the one case that fits. `REPO_ROOT` is the main checkout.

Deleting a branch, local or remote, needs the user's yes in every case below. The git hook (`tools/cantos/block_dangerous_git.py`) blocks commands that discard work, so these recipes avoid them.

## The merge printed 0 conflicts, or you read it through a filter

Never read `git merge` through a counter or a narrow `grep`. Three results look the same: merged clean, merged with conflicts, and never ran. Read the whole output. Then confirm from git itself: `git log --oneline -1` and `git diff --name-only --diff-filter=U`.

## Git answers about the wrong branch

Use `git -C <path>` in every command. One earlier `cd` can send every later command, `merge` and `reset` included, to another tree.

## The merge said "Auto-merging" but code from `main` is gone

The default strategy can take a whole block from an old branch without a conflict. Rebase the branch on current `main` first, so that the conflict appears or the two changes combine. After the merge, search for one signature of each change that `main` already had in the files that the merge touched. If you cannot name a signature, you do not know the merge well enough to trust it.

## Another session holds the main checkout

Do not merge in `REPO_ROOT`. Its branch can change while you work.

1. `git fetch origin`, then rebase the feature branch on `origin/main`.
2. `git worktree add --detach <temp path> origin/main`. Use a detached worktree, because local `main` may be checked out elsewhere.
3. Merge there with `--no-ff`, then `git push origin HEAD:main` without force.
4. `git worktree remove <temp path>`.

Never point `main` at the `HEAD` of a shared checkout that is on another branch. It puts the other session's commits on `main`.

**If that already happened and nothing is pushed:** use `git reset --mixed <other session's tip>`, which keeps their uncommitted files. Put back only the files that the bad merge wrote, one at a time, with `git show <tip>:<file> > <file>`. Then ask the user before you move `main` back to `origin/main`.

If the main port serves that shared checkout, leave it and report it. If it serves a folder that is not in `git worktree list`, the server is a leftover, and you can restart it on the finished build.

## Rebase gives add/add conflicts for content that `main` already has

The branch's commits reached `main` through an earlier merge, and the rebase replays them. Abort with `git rebase --abort`. Preview the real result, which changes nothing:

```bash
git merge-tree --write-tree main <branch>
git diff main...<branch> --name-status      # the branch's true difference
```

If the preview is clean, a plain `git merge --no-ff <branch>` is right.

## A branch moved a file that another branch edited

Git shows a large conflict on the old path and none on the new one. If you take the branch's side, you lose every change that others made to the old file, and the build stays green. Rebuild the new file as a three-way merge:

```bash
git -C $REPO_ROOT show $MERGE_BASE:<old/path> > /tmp/base
git -C $REPO_ROOT show $MAIN_BEFORE_MERGE:<old/path> > /tmp/ours
git -C $REPO_ROOT show $BRANCH:<new/path> > /tmp/theirs
cp /tmp/ours /tmp/merged
git merge-file -L main -L merge-base -L branch /tmp/merged /tmp/base /tmp/theirs
cp /tmp/merged <new/path>
```

Resolve the few real conflicts by hand, then search the new path for a marker from each other branch. The sign of this case is a file that shrinks by more than 90% while a new file of about the same size appears.

## Both sides added to the end of the same file

For CSS or a log, keep both. For code, the closing bracket after the conflict belongs to only one side, so the other side is left open. Read the seam after you keep both, and run the typecheck.

## A project that has diverged far and is absent on `main`

If the whole project is under `projects/<name>/` and none of its paths exist on `main`, do not merge the branch. Bring only its paths:

```bash
git -C $REPO_ROOT archive <branch> projects/<name> | tar -x -C $REPO_ROOT
git -C $REPO_ROOT add projects/<name>
git -C $REPO_ROOT commit -m "<message>" -- projects/<name>
```

Keep the branch as the full history. Do not bring its copies of shared files (`registry/index.md`, brain files, `references/gotchas.md`, `decisions/log.md`), because `main` has newer ones. Add the needed lines by hand.

## Several branches diverged far and overlap each other

This case is for a project that `main` already has. The difference against `main` shows many deletions that the branch never made, because `main` moved on.

1. Prove that `main` did not touch the project since the oldest fork: `git log <oldest merge base>..main -- <paths>` is empty.
2. In a separate worktree, rebase the branch with the least overlap and merge it.
3. For each other branch, apply only its net change, so each overlap is resolved once:

```bash
git diff $(git merge-base <snapshot> <branch>) <branch> -- <project paths> | git apply --3way
```

4. When a conflict mixes two features, read both files with `git show <side>:<file>` and keep both.
5. After each step, search for a marker of the new feature and of every earlier one. Run the typecheck and try each feature before you land it.

## `main` may already hold a newer version of an old branch

Search `main` for the branch's own names first: `git grep -c "<symbol>" main -- <files>`. If `main` already built the same feature, a full merge brings back an older copy. Bring only the files that exist nowhere else, check that they compile, and say in the commit that they are not connected yet. Tag the full branch to keep it.

## A note says that a branch is superseded

The branch that wrote the note could not check that claim. Take 6 to 10 names that only the "superseded" branch has, and search for them on the branch that is said to replace it. A name with zero matches is work that exists nowhere else. Recover it with `git cherry-pick`.

## `main` has many new commits, but only documents

List what they touched: `git log <merge base>..origin/main --name-only -- projects/<name>/`. If they are all notes and logs, rebase directly. Conflicts stay in the documents, where you keep both sides.

## Retire a backup branch

After a project lands by path or by net change, its branch is not an ancestor of `main`, and `git branch -d` refuses it. Do not merge it to make the message go away. Compare first with `git diff --stat main <branch> -- projects/<name>`. If `main` is the same or newer:

```bash
git tag -a archive/<name>-history <branch> -m "<what it holds>"
git push origin archive/<name>-history
git rev-parse archive/<name>-history^{commit}     # must equal the branch tip
```

With the user's yes, delete the branch. Restore it later with `git checkout -b <name> archive/<name>-history`.

## Old merged branches on the remote

When the user asks for a full clean-up, check each one with `git merge-base --is-ancestor origin/<branch> main`. An ancestor loses nothing when its name is deleted. Keep every branch that has unmerged commits or belongs to another project.

## An unattended run, and a branch you cannot verify

Never push a merge that you could not test. Tag the tip of each such branch and push the tag, so nothing can be lost. Then report one line per branch, MERGE or ARCHIVE, with the reason. The user answers yes or no instead of auditing the branches.

## A fresh worktree has no packages

Run `npm ci` in the app folder, and again after you merge a branch that adds a dependency. Do not symlink another checkout's `node_modules` (`references/gotchas.md` → Worktrees). Copy the ignored `.env.local` too.

## `git worktree remove` refuses

Build folders such as `.next/` and `.playwright-cli/` block it even after the merge. Look at what is there, then delete the folder by hand and run `git worktree prune`.

## React hydration errors after the merge

A client component that reads `document` or `window` during the first render is the usual cause. Render it only after a `mounted` state that an effect sets.

## Claude Code's worktree exit says "N commits, will discard"

It counts from the original base, so a rebased and merged branch looks unmerged. Before you accept, check that `git branch --merged main` lists the branch and that `main` and `origin/main` are the same commit.
