# Sub-agent Conventions

Read this before you dispatch a sub-agent. Definitions and dispatch models are in `workflows/cantos/create_sub_agent.md`. How each harness starts sub-agents is in `references/harnesses.md`. If your harness has none, do the passes yourself, one after another, and keep the same brief habits.

"Lead" means the session that dispatches. "Hand" means the sub-agent.

## Harness facts a brief must account for

- **The working directory can move.** The harness can put a hand back in the main checkout in the middle of a task. Write literal absolute paths in every command, and check `git rev-parse --show-toplevel` before each commit.
- **A silent hand can be stopped.** Claude Code ends a hand after about three minutes with no output. Run deploys, browsers and long tests in the background, with a log that the hand polls in the foreground. Split long reasoning by output file.
- **A finished background job may not wake a hand that ended its turn.** Tell it to wait in a loop on the job's output file and to print progress at least every two minutes.
- **A permission prompt has no one to answer it.** A hand that hits one looks busy until the user sees it. Brief hands to create files with the edit tools, to use a new folder for each round, and never to run `rm`.
- **The whole brief goes in the spawn call.** A hand may never read a later message, or may answer old ones first. If you must add something, send one complete note. Tell a hand that delivered that it is done, or stop it, because a queued instruction runs again when it resumes.
- **One workspace, one writer.** Two hands in one worktree share the tests, the build cache and the dev server. Give each file one owner, and say who commits it. Do not start a replacement in a folder that the first hand still writes to.
- **Shared files stay with the lead.** A project's `context.md`, `registry/index.md` and `decisions/log.md` are never in a hand's brief. Hands report, and the lead writes once at the end.

## The brief

- State the goal, the files to read, what you already ruled out, and what is out of scope.
- Quote the user's own words, not your reading of them. List diagnoses as candidates to test, not as orders.
- Cite file and line for every fact that you hand over. Say that a claim the evidence contradicts must be reported back, not implemented.
- The most concrete line in the brief becomes what the hand optimizes. Make it the thing the result is judged on. An example overrides prose, so check your examples first.
- Name every test suite that covers the changed symbol (`grep -rl "<symbol>" tests/`). A hand runs only what you name.
- If the hand edits a record that a person also edits, ask for a targeted old-to-new edit, or for a check that the live record still matches the base.
- Announce anything that will open on the user's screen. Browsers run headless and muted by default.
- Ten or more identical mechanical items can go to a local model instead (`tools/cantos/local_llm.py`, if it is set up).
- Ask for one report per batch. Every message from a hand wakes the lead with its whole context, and on a long session that is the main cost of delegation.

## Checking the result

- Check a hand's claimed edits on disk in the turn in which you act on them. An idle notice proves dispatch, not completion.
- "Running" does not prove work. If a hand is silent for about 15 minutes, look at the age of its output files and its transcript. Replace a dead hand with a fresh one and a complete brief.
- A hand that died can leave edits that look finished. Check the files before you brief a new one from the current state. Running the same brief again can apply a change twice.
- After two failed attempts at the same request, do it yourself or tell the user.
