# Workflow: System-Wide Rename

**Owner:** Cantos (shared) · **Use when:** a name must change across the whole repo: a product, a folder, an identifier or an assistant, in code, documents, images and several worktrees.

An improvised rename misses binary files, can damage `.git`, and mixes with other sessions' work.

## Principles

- **Exact, not approximate.** Use one script that keeps the case and gives the same result on a second run. Do not let a model edit file by file.
- **Dry run first.** It shows the serious mistakes, such as a walk into `.git`, before they happen.
- **Keep history.** Dated records keep the old name: `decisions/log.md`, `archives/`, `memory/sessions/`, `logs/`. Add a new decision entry that states the new name.

## Steps

1. **Gate.** Follow the Pre-Maintenance Gate in `.assistants/cantos/cantos.md`. Note the worktrees, the unpushed commits and the uncommitted work in each tree.
2. **Measure.** `git grep -Iil <term>` finds text. `grep -ril <term>` also finds binary files. `find . -iname '*<term>*' -not -path './.git/*'` finds names. Sort the hits into brand text, paths, code identifiers, domains and history.
3. **Write the map.** List `Term → New`, `term → new` and `TERM → NEW`, the special cases, and what to leave alone. Ask the user before you rename a folder, a package or a deploy ID, because those break builds and live services. Plain text needs no question.
4. **Write the script.** Keep it in `.tmp/`. Match without case, or files that hold only capitals are missed. Skip `.git`, worktrees, `node_modules` and build folders with `-prune`. Do not use `find -depth`, because it disables `-prune`. Rename the deepest paths first, and never overwrite a path that exists.
5. **Dry run on your tree.** Read the whole list of moves. Repeat until no protected path appears.
6. **Apply it.** Then make the edits that need judgment, such as a sentence that explains the old name. Search again without case. Only history may remain.
7. **Make rendered files again.** A PDF or an image cannot be changed by text. Fix its source, render it, and look at the result.
8. **Other worktrees.** Run the same script in each one, then check each one with a separate search. Leave a tree with another session's uncommitted work alone until the user agrees.
9. **Commit** in one step, by explicit path.
10. **Verify the remote.** Done means committed and pushed, not only changed on disk.
11. **Close.** Search the live tree, without `archives/`, for the old name. Each hit is either history or a mistake. Check live pointers into `archives/`, whose folders keep their old names. Run `python3 tools/cantos/system_health_check.py`.
