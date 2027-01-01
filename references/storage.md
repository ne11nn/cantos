# Storage

Consult when a job will write more than about 5 GB, when the health check reports low disk space, or when you create a worktree in a large repo.

## The rule

Disk is a budget. Intermediate output is disposable, and the session that made it deletes it. Delete a superseded render, build or download when its replacement passes. Check free space before a large job.

## Disposable or source

- **Disposable:** render frames, test renders, build folders (`.next`, `dist`), package caches, downloads that you already used, test screenshots.
- **Source:** anything a command cannot make again, such as recordings, captures, approved final files and anything a person wrote.
- Age alone never proves that a folder is disposable. Ask the session that made it, or read its notes.

## Measure

```bash
df -h .                                         # free space
du -sh .claude/worktrees/* | sort -h            # size of each worktree
du -sh ~/.npm ~/.cache 2>/dev/null              # caches
find . -name '*.png' -size +5M -not -path './.git/*' | head
```

Measure what a delete gives back. Package folders in several worktrees can be hard links to one copy (`stat -c %h <file>` on Linux, `stat -f %l <file>` on macOS, above 1). `du` counts each one in full, but the space returns only when the last link goes.

Before you delete a copy of code, compare it with git (`git hash-object <file>`, then `git cat-file -e <hash>`). Delete only files that git holds.

## Sparse worktree

Every full worktree costs the size of the tracked files. If the repo holds large media, check out only the folders that you need:

```bash
git worktree add --no-checkout -b <branch> <path> origin/main
git -C <path> sparse-checkout set <folders you need>
git -C <path> checkout <branch>
```

To take everything except one heavy folder, use patterns:

```bash
printf '%s\n' '/*' '!/projects/<name>/media/' | git -C <path> sparse-checkout set --no-cone --stdin
```

Pass the patterns with `--stdin`, because an unquoted variable does not split into words in zsh and the checkout comes out empty. If a test needs a file from an excluded folder, add it with `git sparse-checkout add <folder>`.
