# Tactical Gotchas

Library quirks, environment traps and narrow tool failures worth not hitting twice. This file does NOT load at session start. Read it on demand, by heading:

```bash
grep -nE '^#{2,3} ' references/gotchas.md | grep -iF -- '<noun>'
```

Each entry is a symptom, a cause and a fix. Add one only after you saw the failure. If an entry becomes a cross-cutting principle, move it to the brain file it governs. If a tool change makes it obsolete, move it to `archives/`. A quirk of one project belongs in that project's own folder, not here.

Sections: Codex CLI, Antigravity CLI, tmux and MCP, Claude Code sessions and hooks, Sub-agents and workflows, Git on a shared checkout, Worktrees, GitHub and scheduled jobs, Environment variables and secrets, Vercel, Cloudflare, Dev servers, Browser and Playwright, Verification, CSS and Tailwind, React, Next.js, Node and npm, Python, Databases, LLM APIs and local models, Documents, Audio, Shell and operating system.

## Codex CLI

### `codex exec` reads stdin, so a batch loop loses prompts

A script that loops over a prompt list and runs `codex exec` loses items, because each call consumes the loop's own stdin. Give every scripted call `</dev/null`. After each wave, list the output folder, since a file is sometimes written under a slightly different name than you asked for.

### The Codex sandbox cannot serve, browse, fetch or commit

Under `workspace-write`, a Codex run usually cannot do four things that the calling session can:

- **Reach the network.** DNS fails (`nodename nor servname provided`), so no live API check.
- **Bind a port.** No dev server.
- **Launch Chromium.** On macOS it dies with `MachPortRendezvousServer ... Permission denied (1100)`.
- **Write git metadata or anything outside the repo.** `git add` and `git commit` fail with `Unable to create '.git/index.lock': Operation not permitted`. A linked worktree's metadata lives outside the worktree, so it fails there too.

The dangerous part is the report, not the limit. A run that could not render can still list a plausible output file, while the file on disk is the previous run's. Check a generated artifact by its modification time against its source, never by existence or size.

**Fix:** give Codex file edits and static gates (typecheck, lint, unit tests). Say in the brief: "do not launch a browser or start a server, and do not commit or push. The lead serves, verifies and commits." Without that line, every run rediscovers the same walls and hands the steps to the user.

### The Codex sandbox blocks a local model server

A call to Ollama on `localhost:11434` fails inside `codex exec` with `Operation not permitted`, while the same command works in your shell. The sandbox denies the connection. For one run, pass `-s workspace-write -c sandbox_workspace_write.network_access=true`. Do not store that in `~/.codex/config.toml` without thought: it grants full network access, not only localhost.

### A Codex worker launched from Claude Code ignores worktree isolation

Launching the Codex plugin's rescue agent with `isolation: worktree` isolates the Claude wrapper, not the external Codex process. Given a relative path, Codex can resolve it against another checkout and write there. The sign is `git status` showing your files as modified with older or foreign content.

**Fix:**

1. Commit your own work before you launch a second editor.
2. Give Codex an absolute worktree path and "edit only under this path".
3. When it returns, run `git status` and grep for a symbol you know you committed. Restore a regressed file before you do anything else.
4. Use in-process sub-agents for parallel edits, and Codex for diagnosis, a second opinion or an isolated task.

### A dead job blocks `--resume` in the Codex plugin

`task --resume-last` can refuse with "Task is still running" long after the process died, because the record outlives it. Read the PID from `status <id> --json`, confirm with `ps -p <pid>`, then `cancel <id>`. `task --fresh` also works.

### Codex strips environment variables from MCP child processes

With `[shell_environment_policy] inherit = "core"`, a stdio MCP server added by `codex mcp add` does not receive variables such as `TMUX` and `TMUX_PANE`. A tmux messaging server then reports its sender as `unknown`. Add `env_vars = ["TMUX", "TMUX_PANE"]` under `[mcp_servers.<name>]` in `~/.codex/config.toml`, and check with `codex mcp get <name>`.

### Codex `/rename` appends the folder to the tmux pane title

Codex sets `pane_title` to `<session name> | <folder>`. Claude Code sets `✳ <session name>`. Strip the suffix or the prefix before you match a pane title to a session name. `tools/cantos/tmux_bridge_sync.py` is the place for that logic.

## Antigravity CLI

### `auto` mode is missing on Ubuntu 24.04

`agy` defaults to `"agentMode": "auto"`, which needs the Linux terminal sandbox. Ubuntu 24.04 sets `kernel.apparmor_restrict_unprivileged_userns = 1`, so `unshare -Ur true` fails with `Operation not permitted`. `agy` then disables the sandbox without a message, hides `auto` from `Shift + Tab` and `/config`, and runs in `default` mode.

**Fix on a machine you own:** write `kernel.apparmor_restrict_unprivileged_userns = 0` to `/etc/sysctl.d/99-agy-userns.conf`, run `sudo sysctl --system`, check that `unshare -Ur true` succeeds, and restart `agy`. A narrower option is an AppArmor profile that grants `userns` to the `agy` binary only.

### The agent cannot edit Antigravity's own settings file

Antigravity protects `~/.gemini/antigravity-cli/settings.json` from the agent, for reads and writes. Change the permission mode with `/config`, `Shift + Tab` or `--mode=auto`, or edit the file in your own shell.

## tmux and MCP

### Claude Code `/doctor` reports an MCP setup issue

Run `claude mcp list` and find the server marked `Failed to connect`. An HTTP server whose header is `Authorization: Bearer ${SOME_TOKEN}` sends an empty token when that variable is unset, and the handshake fails. `claude mcp get <server>` shows the header.

**Fix:** store the token in the `env` block of `~/.claude/settings.json`, not in the repo. Test the token with one authenticated request first. MCP servers connect at startup, so restart. `Needs authentication` is a different state: you have not signed in to that server, and you can ignore it if you do not use it.

### Never pre-escape a string for an MCP tool

MCP string arguments travel unchanged. Write `&`, not `&amp;`, or the record stores five literal characters. Read the value that the tool echoes back, not the value you meant to send.

### A paste into another tmux pane does not run a slash command

A pasted `/goal ...` arrives as text in a terminal UI and starts nothing. Send the text as keystrokes with `tmux send-keys -l`, then send Enter as a separate call, and read the pane to confirm. Text can stay in the input box until a second Enter.

### Hook or plugin intercepts `curl` in the shell

A context-saving plugin can refuse or rewrite `curl` and `wget`, so a `POST` to your dev server never lands and the tool returns a notice instead. Use the tool that the notice names, or drive the request from Python:

```python
import json, urllib.request
req = urllib.request.Request("http://localhost:3000/api/foo", method="POST",
    data=json.dumps(body).encode(), headers={"content-type": "application/json"})
print(json.loads(urllib.request.urlopen(req, timeout=75).read()))
```

For a public site behind Cloudflare, set a browser `User-Agent`. Python's default one often gets a 403.

### A page-size parameter is not a row limit

A listing API given `maxResults: 50` answers 200 with the first 50 rows and a `nextPageToken`. Nothing says that more rows exist, so a caller without pagination under-reports. Calendar, mail, file, Notion and GitHub listings all work this way. Paginate before you widen a window. If you cap the number of pages, report it when the cap stops the loop.

## Claude Code sessions and hooks

### An instruction-file edit does not reach sub-agents of the same session

`CLAUDE.md` is copied into the session at start, and every sub-agent you spawn receives that copy. Edit the file and your sub-agents still follow the old text, with no warning. Test a rule change from a new top-level session (`claude -p`, or `codex exec` for the `AGENTS.md` path), never from a sub-agent of the session that made the edit. A session left open for days also runs on the old text.

### A `PreToolUse` hook matches the command text, including text you are deleting

A guard that blocks a dangerous command reads the command string. It also fires when that string sits in a heredoc, a commit message or a search pattern, even if the edit removes it. Name the behavior in prose instead of spelling the command, or build the string in parts. Write files with the file tools, not with a heredoc.

### A secrets guard cannot see everything

`tools/cantos/block_secret_reads.py` blocks common reads of secret files. Keep these habits even when it says nothing:

1. Do not parse the secrets file in a script. `node --env-file=.env.local script.mjs` passes the values without a line of parsing code.
2. Print only key names, counts, lengths or hashes. A settings JSON is a secrets file too, because its `env` block holds tokens.
3. When the user asks to see a value, give the file and the key name. The transcript is not a secure store.

### `$CLAUDE_PROJECT_DIR` exists in hooks, not in the Bash tool

Hooks receive it. The Bash tool's shell does not, so a path built from it starts at `/`. This returns the main checkout from the main tree and from any worktree:

```bash
dirname "$(git rev-parse --path-format=absolute --git-common-dir)"
```

### Hook stdout does not reach the terminal

A hook's output is captured. To send a terminal escape, write to the controlling terminal: `( printf '%b' "$seq" > /dev/tty ) 2>/dev/null`. The subshell matters, because a failed redirect prints its error before a trailing `2>/dev/null` applies. In a remote or tmux-over-SSH session the hook may have no controlling terminal at all.

### A hook cannot recolor the prompt frame

`/color` applies to the current session only, and slash commands are not callable from hooks. For a state color, have hooks write a small state file and let the `statusLine` script read it and print ANSI color.

### The status line does not repaint while idle

The `statusLine` command runs on events, not on a clock, so a state that a hook writes at `Stop` stays invisible until the next action. Set `statusLine.refreshInterval`. Hook changes reload through `/hooks`, but a `statusLine` change needs a full restart.

### A busy indicator must count background agents itself

The `Stop` hook payload has no list of background tasks. Create one marker file per `agent_id` on `SubagentStart` and remove it on `SubagentStop`. On `Stop`, any marker left means "waiting". Clear the markers on `SessionStart`. Put the `session_id` in the path, or parallel sessions overwrite each other. Background shells have no completion hook, so they cannot be counted this way.

### Parallel windows show different rate-limit numbers

The `rate_limits` values in the status-line JSON come from the last API response that session received. The limits are account-wide, so several windows disagree and an idle one is frozen. Share the values through one file and show the highest value seen for the current window. Key it on `resets_at`, or the number never falls after a reset.

### User-scope hooks also run for headless calls

A hook in `~/.claude/settings.json` runs for every session on the machine, including each `claude -p` that a script makes. A sound or banner then fires with no window open. In an attention-seeking hook, read `entrypoint` in the transcript (`sdk-cli` for `-p`, `cli` for a terminal) and return early.

### Bypass mode is not in the Shift+Tab cycle

The cycle is default, accept edits and plan. Bypass is reachable only through `"permissions": {"defaultMode": "bypassPermissions"}` or a launch flag such as `--permission-mode bypassPermissions`. Settings are read at session start, so a change applies to new sessions. Use it only in a sandbox or on a machine you can lose.

### A permission denial is not an obstacle to route around

When the permission classifier refuses an action, stop. Do not try another tool, another browser profile or a token from a signed-in page. Tell the user the exact manual path, and the sentence that would authorize the action. Their explicit instruction in a later turn is what clears it.

### `/goal` takes the whole message

Everything after `/goal` becomes the condition, including a second slash command on the next line. Send `/goal` and `/loop` as two messages.

### A session can stop without warning

A usage limit, a closed laptop or a dropped connection can end a session in the middle of its last checks. For work with a deadline, commit and push the deliverable as soon as it exists, tell the user where it is, and then run the remaining checks. The `resm` skill rebuilds the context afterward.

### Nothing interactive runs in the Bash tool, a hook or the `!` prefix

There is no terminal, so `sudo` fails with `a terminal is required to read the password`. A hidden prompt can be worse: it can succeed with an empty value. Make a script detect the privileged step, print the one line to run in a real terminal, and exit non-zero. For a sign-in that prints a link and waits for a code, run it in a detached tmux session, read the link with `tmux capture-pane -p -J`, and send the code with `tmux send-keys -l`. Never pass a secret through `!`.

### A cloud sandbox reaches few hosts

A cloud routine runs behind a default-deny proxy. Package registries and GitHub work, and most other hosts return 403 by policy. Connectors that you signed in to interactively can be absent in a headless run. Before you design a cloud job that notifies somebody, run one job that only contacts that channel. See `references/cloud-setup.md`.

## Sub-agents and workflows

Conventions for briefs are in `references/sub-agent-conventions.md`. These are the failures.

### A search agent can invent exact paths and line numbers

Agents that map a codebase can agree with each other and still name files that do not exist. The shape of the system is usually right and the coordinates are invented. Confirm each path with `ls` or `grep` before you plan or edit against it.

The same happens with an external API. An agent can read your local code, see that it uses one field, and report that the API offers only that field. Ask for the vendor's page or a captured payload, and reject a report that cites the consumer.

### A heavy agent with a forced schema does the work and then fails

In the Claude Code Workflow tool, a multi-step agent with a `schema` can write its file, never emit the structured return, and throw. Make the file the deliverable and have the agent return one line of text. Keep `schema` for light verdicts. Never ask an agent to return a large payload. Have it write a file and return the path.

### Sixteen heavy agents at once hit the server rate limit

The transcripts show `Server is temporarily limiting requests`, and most agents stop after a few tokens. Run waves of about five, retry with a growing delay, and make each worker skip an item whose output exists.

### Workflow `args` can arrive missing, as a string, or wrong

A workflow that returns in milliseconds with 0 agents usually iterated over empty arguments. Open every script with a guard:

```js
const a = typeof args === 'string' ? JSON.parse(args) : args
if (!a?.items?.length) throw new Error('empty args')
log(`items: ${a.items.length}`)
```

Compare the logged count with the count you built.

### Pass a file path to the next stage, never a cut string

`JSON.stringify(review).slice(0, 24000)` drops findings past the cut, and the next stage passes work that still has them. Write the full output to a file and pass the path.

### The workflow's return value is under `.result`

The task output file is a wrapper (`summary`, `agentCount`, `logs`, `result`). Parse the file and read `.result`.

### A valid schema can hold placeholder text

Schema validation checks the format only. An agent can return `{"summary": "test"}`. Read a sample of each fan-out before you use it, and send a failed item to a fresh agent. Resuming the workflow can replay the cached bad result.

### An agent that waits for a monitor can wait forever

An agent that ends its turn with "waiting for the background job" may never be woken. Brief it to wait in a bounded foreground loop that prints progress. Treat any stop with work still pending as a possible strand, and check on it. After two strands, hand the rest to a fresh agent.

### Ship when one agent of many is stuck

When most parallel agents have returned, treat the last one as timed out. Deliver what you have, and run the missing part again in the background.

### An agent that died in the middle of an edit leaves an unknown state

Do not send the same brief again. It repeats finished edits and misses partial ones. Ask the new agent to class each item as fixed, partial or untouched by its content, then to fix only the rest.

### The user's permission does not travel with a brief

A brief that says "the user approved this deploy" is only a claim to the sub-agent's permission check. Run deploys, sends and publishes in the session that holds the user's message, and delegate the preparation.

### A named agent's mailbox is a queue

A running agent reads messages only between turns. A second instruction runs after the first, even if you already accepted the work, and can rebuild over it. Send one complete message, and stop an agent that is finished (`TaskStop` with its name).

## Git on a shared checkout

These apply when two or more sessions, in any harness, share one clone.

### Isolate any task that commits two or more files

Use a worktree. A feature branch in the shared folder is not isolation, because another session's `checkout` or `reset` moves it under you. The `git status` you saw at session start is out of date within minutes, so run it again before you edit a shared file.

### A bare `git commit` takes other people's staged work

The index is shared across sessions. Commit by explicit path: `git commit <path1> <path2> -m "..."`. Never use `git add -A`. Stage and commit in one sequence, because anything you leave staged, a `git mv` included, can ride in another session's commit.

- A new file must be added first: `git add <path>`, then `git commit <path> -m "..."`.
- Run `git status --short` before and `git show --stat HEAD` after.
- Edit a shared file (the registry, a brain file, a project's `context.md`) and commit it at once. An uncommitted edit there can be swept up too. `git log -S '<your phrase>' -- <path>` finds the commit that took it.

### A commit on local `main` is not private

Another session's `git pull --rebase && git push` publishes your local commits within minutes. Anything that must not reach the remote has to be stopped before `git commit`. Before you push, read `git log origin/main..main` so you know whose commits you publish.

A leaked credential is fixed by rotating it. Rewriting history needs a force push, breaks every other checkout, and does not recall a secret that was public.

### `git add` with one stale path stages nothing

`git add a b c` fails completely if `b` no longer exists, which is common after `git mv`. The next commit still succeeds, with the old content of the renamed file. After `git mv`, add only the new path, and check `git diff HEAD~1 HEAD -- <path>` after the commit.

### No partial commit works during somebody else's merge

`fatal: cannot do a partial commit during a merge` means that the checkout has a `MERGE_HEAD`. Wait for it to clear. `git add` and a bare commit would take the other session's unresolved merge.

### A clean tree can hold content that `git log` did not show

If the file has the fix, and `git log` did not list it, a commit landed between your two commands. `git status` is clean because the content is committed. Read `git reflog`.

### Prove that a test fails before the fix without losing the fix

Commit the fix first. Then check out the old version of the file, run the test, and restore from the commit you just made. If you revert an uncommitted fix and restore from `HEAD`, the fix is gone.

### Backticks in `git commit -m` run as commands

Inside double quotes the shell executes each backticked span and stores its output, usually nothing. The commit succeeds with holes in the sentences. Use `git commit -F <file>`.

### Do not amend a commit after you share its SHA

The old SHA still resolves until garbage collection, then points at nothing. Push a branch before you quote its SHA. To show that two commits hold the same content, compare `git rev-parse <a>^{tree}` and `<b>^{tree}`. A rebase also changes every hash, so quote the hash as it landed: `git branch -r --contains <hash>`.

### "Unmerged" by ancestry can be merged by content

A squash or rebase merge gives new hashes, so the branch shows commits ahead forever. Use both checks:

```bash
git cherry main <branch>        # '-' means an equal patch is already in main
git log --format='%s' main..<branch> | while IFS= read -r s; do
  git log --oneline --fixed-strings --grep="$s" main | head -1
done
```

### Is this branch safe to delete?

The name of a remote branch proves nothing about its content. Ask two questions:

```bash
git rev-list --count <branch> --not --remotes=origin   # commits that exist nowhere on the remote
git merge-base --is-ancestor <branch> origin/main      # is all of it in the pushed trunk?
```

`git branch -d` compares with the branch's own upstream, so it can refuse a branch that `main` fully contains.

### "Branch B lacks my changes" does not mean that B is older

Before you call two checkouts old and new, run `git merge-base --is-ancestor` in both directions, and `git rev-list --count <mine>..<theirs>`. A search for your own markers only shows that they lack your work, not what you lack.

### A merge with no conflict can still lose work

`git merge` can report success and drop code that the other side added. After the merge, grep for one marker of every change that mattered. Cases and recipes are in `references/worktree-merge-cases.md`.

### Untracked files vanish after a rebase

If a commit ran `git rm --cached` on files that stay on disk, a rebase across that commit deletes them from disk. Check that they exist with `ls`, because `git status` is clean when they are ignored. Restore with `git archive <commit-before> <paths> | tar -x`.

### Restore one file without `git checkout --`

A guard can block `git checkout` with a path, since the same verb switches branches. `git show HEAD:<path> > <path>` restores the exact bytes, for binary files too.

### Local `main` has diverged from the remote

Merge it, do not rebase it. A rebase stops on each commit that was already cherry-picked. Preview with `git merge-tree --write-tree main origin/main`. While local `main` is behind, read files with `git show origin/main:<path>`.

### Confirm a push from the remote

`git push | tail` hides a failure. Run `git ls-remote --heads origin <branch>` and compare the SHA with local `HEAD`. If a push over HTTPS hangs with no output while `ls-remote` answers, this form has worked: `git -c http.version=HTTP/1.1 -c http.postBuffer=52428800 push origin HEAD:<branch> </dev/null`. Two settings changed together there, so which one matters is not known.

### `git status` has no `--pathspec-from-file`

Only `add` and `commit` take it. On `status` git prints an error, and a script that reads stdout sees "no changes".

## Worktrees

### A fresh worktree has no ignored files

A worktree holds tracked files only. `.env.local`, `node_modules`, generated media and caches are absent, and the failure rarely says "file missing". List them in the main checkout with `git status --ignored --short <dir>` and copy what the task needs.

Next.js reads `.env.local` from the folder where `next dev` runs, not from the worktree root. A healthy start prints `- Environments: .env.local`.

### Never symlink `node_modules` into a worktree

It looks like a free way to skip an install. Running `npx next dev` through the symlink has emptied the main checkout's `node_modules` within seconds, which breaks every session. Run `npm ci` in the worktree. On macOS with APFS, a copy-on-write clone is fast, costs little disk and shares nothing:

```bash
cmp <main>/package-lock.json ./package-lock.json && cp -Rc <main>/node_modules ./node_modules
```

Delete any symlink that points outside the worktree before you remove the worktree.

### `git worktree remove` deletes ignored files without a warning

It refuses a tree with modified or untracked files, but ignored files do not count. A "clean" worktree can hold the only copy of rendered media or an env file. Run `git -C <wt> status --ignored --short` first, and treat each hit as a blocker until you copied it or proved that you can make it again.

### `git worktree remove` can leave a hidden folder

Git removes the registration first and the files second. If a process holds a file, the folder stays and `git worktree list` no longer shows it. Before you remove a worktree, run `lsof +D <path>` and stop what runs there. A dev server with its root in a removed worktree answers 404 for everything, so run long-lived servers from the main checkout.

### The file tools write to the path you give, not to the worktree

After you enter a worktree, an absolute path that you used earlier still points at the main checkout. Build every path again from the worktree root, and run `git -C <main> status` after the first write.

### A worktree's copy of a shared instruction file is old

The registry, this file, skills and brain files in a worktree date from the branch point. Update the branch from the trunk before you edit them, or make the edit in the checkout where such edits belong.

### `.env` lookup through `--show-toplevel` fails in a worktree

`git rev-parse --show-toplevel` returns the worktree, where ignored files do not exist. Use `--git-common-dir`, as shown under `$CLAUDE_PROJECT_DIR` above.

### A trailing slash in `.gitignore` does not match a symlink

`/public/assets/` ignores a folder. A symlink at that path is untracked, and a broad `git add` commits it with your home path inside. Make a real folder and link its children.

### "N commits will be discarded" after a finished merge

The exit tool counts commits against the branch's own base, so it warns even when `main` has them. Check `git merge-base --is-ancestor <branch> origin/main` and grep for the content on `main`. Then the discard is safe.

### The worktree guard refuses a heredoc

Claude Code's isolation guard rejects a Bash command that it cannot parse. Braces, pipes or a bare `/path` in a heredoc are enough. Create files with the file tools.

### Testing committed code while the folder has other changes

A test result belongs to the tree it ran in. To test what you committed, make a detached worktree at that commit and run the suite there.

## GitHub and scheduled jobs

### A token with `repo` scope cannot push workflow files

GitHub refuses a push that touches `.github/workflows/` unless the token has the `workflow` scope. Push that commit over SSH, or add the scope. If port 22 is blocked, GitHub also answers SSH at `ssh.github.com` on port 443.

### A scheduled GitHub Action can start hours late

GitHub gives no start guarantee. Do not use `schedule` for something that must happen at a clock time. Let a daily job prepare work ahead, so a late run changes nothing for a user.

### The repository traffic API needs a personal token

`GITHUB_TOKEN` gets a 403 from `/repos/{repo}/traffic/...`, whatever its `permissions`. Use a token with push access, stored as a secret. GitHub keeps 14 days of traffic, so save a daily copy if you want a total.

### A large repository fills the runner

`actions/checkout` plus an install can end with `No space left on device`, and the step may show no conclusion. Set `sparse-checkout:` to the folders that the job needs. Fixing one failure often reveals the next, so follow each run to its end. A job with `continue-on-error: true` does not fail the run.

### A cloud routine's cron is in UTC

The server-side routine reads its cron expression in UTC, while an in-session timer uses local time. Read `next_run_at` in the response to learn the real time.

### An in-session timer dies with its session

Write any check that must happen into the project's `## Active Issues`, with its date and command, when you create the timer. A job that must survive goes in `tools/cantos/scheduled_tick.py` or your system's scheduler.

### launchd calendar jobs keep the old timezone

On macOS, a `StartCalendarInterval` job can keep the timezone that was active when it was first registered, also after you unload and load it. The job fires at a constant offset with no error. Use one `StartInterval` job that runs every few minutes, and let the script compare `datetime.now().astimezone()` with its table. `tools/cantos/scheduled_tick.py` works this way. On a laptop, no job runs while it sleeps, so design for late runs.

### launchd jobs cannot read `~/Documents`

The job exits with 78 and an empty log. macOS privacy protection blocks the folder. Give Full Disk Access to the real interpreter binary, or keep the repo outside the protected folders. An interpreter upgrade changes its path, and the permission is lost. Send logs to `~/Library/Logs/<name>/`.

### `launchctl submit` runs the job again when it exits

It keeps the job alive, so a test sends its message twice. Test through the real schedule, or remove the label at once.

### A long job delays every job behind it

If one tick runs its jobs in sequence, start a long one with `subprocess.Popen(..., start_new_session=True)` and read its log on a later tick.

### A poller that alerts on the same event forever

The stored boundary has seconds and the source has microseconds, so "newer than the last one" matches the last one again. Keep the full precision. Test both sides: at the boundary the query returns 0 rows, and one microsecond earlier it returns 1. Put the age of the event in the first line of an alert.

## Environment variables and secrets

### A comment inside quotes becomes part of the value

`KEY="sandbox   # change for production"` stores the whole string. A comparison with `sandbox` is then false, and the code can fall through to its production default. Put comments on their own line, and make the safe environment the default.

### An exported variable is not proof that code reads it

`ps eww -p <pid>` shows that the process has the variable. It does not show that a line of the running code uses it. Grep the deployed branch for the name, and find a log line that prints the resolved value.

### A missing production variable can hide behind a fallback

A feature that degrades when its variable is absent returns 200 and plausible output while it is off. Read the variable back on each deploy target (each Vercel project, each Worker), and check the real effect, not the status code. A shared credential that you add for one feature can also switch on another that checks for it, so grep for every reader.

### Next.js expands `$` in `.env` values

`@next/env` runs values through `dotenv-expand`. A hash such as `scrypt$16384$8$...` loses its parts, and every login fails as if the password were wrong. Write each `$` as `\$`, also when you export the value in the shell. Vercel and Cloudflare set the variable directly and do not expand it.

### Sourcing a root `.env` into a build changes `NEXT_PUBLIC_*`

Shell variables win over `.env.local`, and `NEXT_PUBLIC_*` values are compiled into the bundle. Sourcing a whole file to get one deploy token can bake in a wrong URL. Extract the one key that you need:

```bash
export DEPLOY_TOKEN="$(grep -E '^DEPLOY_TOKEN=' .env | cut -d= -f2-)"
```

### An ignored file is per-checkout

"The file is gone" is a statement about one folder. Look in every worktree before you report it lost.

## Vercel

### New Vercel projects ship SSO-protected — production returns 401 until you disable it

A freshly created Vercel project can deploy with **Vercel Authentication on by default** (`ssoProtection.deploymentType = "all_except_custom_domains"`). The deploy reports `READY`, but every `*.vercel.app` URL returns **HTTP 401** and serves a `vercel.com/sso` login wall — so the public can't open it. There is no CLI flag to toggle this; use the REST API with the CLI's own token:

```bash
# token the CLI stored at login lives in the Vercel CLI's auth.json
TOKEN=$(node -e "const fs=require('fs');process.stdout.write(JSON.parse(fs.readFileSync('<path-to>/com.vercel.cli/auth.json','utf8')).token)")
# projectId + orgId(teamId) are in ./.vercel/project.json after the first deploy
curl -s -X PATCH -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  "https://api.vercel.com/v9/projects/$PROJ?teamId=$TEAM" \
  -d '{"ssoProtection":null,"passwordProtection":null}'
```

Then re-`curl` the production alias and confirm 200 + a real app marker (not `vercel.com/sso`) before reporting done. First deploy may also fail once with a transient `"Internal Server Error" / deploy_failed` — just re-run `vercel deploy --prod`.

### A Next.js route doing slow LLM calls needs `export const maxDuration` (default 10s kills it → non-JSON page)

A Next.js App Router route handler (`app/api/.../route.ts`) defaults to Vercel's **10s** serverless function limit. A route that makes a slow LLM call (commonly ~8-14s) gets killed mid-flight and Vercel returns a **non-JSON gateway/timeout page** — so a client doing `await res.json()` throws a raw `SyntaxError` ("Unexpected token <") that surfaces to the user as a "malformed JSON" error. Fix: `export const maxDuration = 60` (and `export const runtime = 'nodejs'` if streaming a `ReadableStream`) at the top of the route. Local `next dev` ignores `maxDuration`, so this bug is **prod-only** and won't reproduce on localhost. Defense-in-depth: guard the client `res.json()` too (read `res.text()`, try/catch the parse, show a friendly message) so neither a timeout page nor a provider hiccup ever renders a raw parse error.

### Linked static site → `npx vercel deploy`, not an MCP deploy tool

For a linked static site (has `site/.vercel/project.json`), deploy with:

```bash
npx vercel deploy --prod --yes --cwd <site>
```

Deterministic against the linked project. A param-less Vercel MCP deploy tool has an ambiguous "current project" in a monorepo and can deploy the wrong subproject. Prefer the CLI.

Replace symlinks with real file copies first, then verify the production alias serves the new build (`curl` a unique marker) before reporting done — Vercel does not follow symlinks in static deployments.

### Subdirectory pages need `trailingSlash: true`

Vercel deployments with subdirectory pages (e.g., `/v1/`, `/v2/`) break relative asset paths unless `vercel.json` sets `"trailingSlash": true`. Without it, `/v2` resolves CSS/JS relative to `/`, not `/v2/`.

```json
{ "trailingSlash": true }
```

### `vercel env pull` returns empty strings for encrypted secrets

`vercel env pull --environment=production .env.local` overwrites the local file with a Vercel-formatted env file, but Encrypted-marked variables come back as `KEY=""` (empty quoted string). The CLI does NOT decrypt encrypted env vars during pull — only plain ones. The pulled file LOOKS complete (all keys present) but is missing every actual secret. The downstream feature breaks silently because empty strings are valid env values.

**Recovery options:**
- For endpoints whose URL is reproducible from a deploy command: redeploy and capture the printed URL.
- For other secrets: paste from the provider's dashboard, OR copy `.env.local` from another working checkout BEFORE running `vercel env pull`.
- NEVER use `vercel env pull` to recover a secret — it cannot return one.

If you must run `vercel env pull` for other reasons (e.g. to capture non-secret build flags like `VERCEL_GIT_COMMIT_*`), back up the local `.env.local` first and merge the diff manually.

### `BUILD_ERROR: npm install exited with 1` → deploy with `--prebuilt`

A first-time Vercel deploy on a Vite/TS site can fail at the install step with `npm error Invalid Version:` even when the local lockfile installs cleanly. Vercel's build sandbox uses a stricter npm parser than the local one and can reject lockfiles that resolve fine locally.

**Fix:** build the `.vercel/output` directory locally and deploy the prebuilt artifact — bypasses Vercel's install entirely:

```bash
npx vercel build --prod --yes        # writes .vercel/output/
npx vercel deploy --prod --prebuilt --yes
```

The `--prebuilt` flag tells Vercel "upload my output, don't run install or build." Reliable even when the standard `vercel deploy --prod` install path errors out.

### CSP — allowlist analytics beacons, and `fetch()` is `connect-src` not `form-action`

A `_headers` / response-header CSP is **only enforced on the live host** — a local `python3 -m http.server` ignores it entirely, so a too-strict CSP passes every local check and only breaks live. Always re-run the sweep against the deployed URL asserting **0 CSP violations** (console `Refused to` / `violates the following Content Security Policy`). Two common misses:

- **Analytics beacons** auto-inject a script (needs `script-src`) and beacon to a collector host (needs `connect-src`). When analytics is enabled the beacon appears with no code change, so a CSP written before enabling it blocks it.
- **`fetch()` form submissions are governed by `connect-src`, NOT `form-action`.** `form-action` only covers full-page `<form>` navigations. An AJAX form posting to a third-party endpoint needs that host in `connect-src`; allowing it only in `form-action` silently blocks the fetch.

Build the CSP against exactly what the pages load: fonts (`fonts.googleapis.com` style + `fonts.gstatic.com` font), any Maps iframe origin (`frame-src https://www.google.com`), analytics, and every `fetch` endpoint. Inline `style=""` attributes force `style-src 'unsafe-inline'`; a `<script type="application/ld+json">` block is data, NOT subject to `script-src`. Removing an unused CDN lets `script-src` stay strict with no `'unsafe-inline'`.

### A deploy from a folder publishes uncommitted work

`vercel deploy`, `wrangler deploy` and any build of the working folder ship what is on disk. Production can then run code that git does not hold, and a deploy from an old worktree can remove a change that was live. Run `git status` on the build folder first, and commit before you bundle.

The same applies to work that waits for approval. If it is merged to a folder that somebody deploys, the next routine deploy publishes it. Keep it on its branch.

### `vercel deploy` does not read `.gitignore`

It uploads everything except a fixed default list (`.git`, `node_modules`, `.next`, `.env.local` and similar). A bare `.env` is not on that list. Exclude private or scratch folders in `.vercelignore`. An ignored asset that the app serves ships only from the folder that has it.

### `vercel deploy` links to a project named after the folder

With no `.vercel/` folder, the CLI creates or links a project named after the current folder. Your real domain then stays on the old build while the deploy says `READY`. Check `projectName` in `.vercel/project.json`, or run `vercel link --yes --project <name>` first.

### A deploy from inside a git repo lands blocked

On some teams the CLI attaches git metadata, and the deploy ends `BLOCKED` or "Not authorized" although the login is fine. Copy the site folder outside the repo and deploy from the copy. Read the state from `vercel inspect`, because the CLI can show a refused build as `Building`.

### A 200 on the domain does not prove that the new build is live

An alias proves routing, not content. A stale build answers 200 on every old path. Check something that only the new code has: a new route, a new string, or a token in the hashed client chunk. On a site with a login, fetch the chunk from a signed-in page.

### The CLI hangs in a headless sandbox

`vercel login` and `vercel whoami` can block when there is no credential store. Pass `--token`. `.vercel/project.json` is ignored by git, so write it by hand with the project and team IDs.

## Cloudflare

### Pages serves old and new paths together for about a minute

After a deploy, `/` can be new while `/pricing` is old. Request the same path with a random query string before you call the deploy broken. A mix of old and new is propagation. Old everywhere is a bad deploy.

### A Pages deploy replaces the whole site

Every file that is absent from the folder is absent from the site. Stage the complete site in a folder outside the repo, and keep notes and scripts out of it, because they get published. Verify with a full `GET` of one new file and one old file, since `HEAD` has no `content-length`.

### `wrangler deploy` ships the last build, not the current source

With OpenNext, `wrangler deploy` uploads what `.open-next/` holds. After a merge it can publish the previous commit and report success. Use the script that builds and deploys, then test the changed behavior on the live site. The same applies to every build-then-upload pair.

### `wrangler pages project create` can create a Worker

It can also write `wrangler.jsonc` and `.wrangler/` into the asset folder, and then `pages deploy` says that the project does not exist. Create the project through the API (`POST /accounts/<id>/pages/projects`), delete those files, and list both Pages projects and Workers to see what you made.

### A Worker far from its database is slow

A Worker runs near the visitor, so each query crosses the distance to the database, and a connection setup crosses it several times. Set `placement` in `wrangler.jsonc` to the database's region. It is one config line, so try it first.

### Workers static assets ignore `Range` requests

They answer 200 with the whole file, so dragging a video jumps back to the start, while localhost works. Route the video paths through a small Worker that answers 206.

### postgres.js on Workers stalls on parallel queries

A Worker has a small limit on open sockets, and a client per call exceeds it. Keep one client per request, keyed on the request context, and run its queries in sequence. A process-wide client fails with "Cannot perform I/O on behalf of a different request". Unit tests under Node do not show any of this, so load a real page through `wrangler dev`.

### Cloudflare Registrar domains stay with the registering account

A domain bought through Cloudflare cannot use another account's nameservers, and a Pages apex domain must be in the same account as the project. A proxied cross-account CNAME gives Error 1014. Put the project in the account that owns the domain.

## Dev servers

### A 200 on a reused dev-server port is NOT proof you're testing your branch

Stop-hooks and parallel sessions can hold a port and serve **stale or wrong-checkout code**; `curl` returning 200 looks correct while the page is from a different worktree. Before trusting any verification on a port that's already listening:

```bash
lsof -i :<port> | grep LISTEN          # get the PID
lsof -p <PID> | grep cwd               # confirm cwd matches THIS worktree's checkout
```

If the cwd doesn't match, do NOT reuse the server — pick a different free port and start your own. This silently renders another session's build into a verification cycle if unchecked.

### Bind to `0.0.0.0` (not `127.0.0.1`) to preview on a real device

Loopback (`127.0.0.1` / `localhost`) is unreachable from other devices on the LAN. To preview on a phone/tablet, bind the dev server to `0.0.0.0` and use the machine's LAN-IP URL (`ipconfig getifaddr en0` on macOS), not `localhost:<port>`.

### Diagnostic servers die the moment their purpose is served

Any extra dev server spun up beyond the one-per-worktree-session rule (e.g. a regression baseline on the base commit, a side-by-side comparison) gets killed the moment its purpose is served — never left running into the next exchange. When asked "why so many ports," the answer is usually parallel worktree sessions each owning one server; map every listener (`lsof … cwd`) before explaining, and only ever kill servers you started.

### `SessionStart` / `UserPromptSubmit` auto-spawn hooks run from the MAIN repo path, NOT your worktree

When a project's `.claude/settings.local.json` defines a hook that auto-spawns a dev server, the hook command `cd`s into the **primary checkout**, not the worktree where the session is happening. Editing files in the worktree and refreshing the auto-spawned port appears to do nothing because the server is compiling the main checkout. Symptom: a screenshot shows the OLD HTML even though grep on the worktree file confirms your edit landed.

Fix: spin a separate dev server from the worktree on a different port (`./node_modules/.bin/next dev -p <port>`) and test against that. The auto-spawned server is for whoever owns main; worktree sessions stay on their own port the whole time. Confirm cwd before reusing any port (see the `lsof … cwd` recipe above).

### `pkill -f` can kill your own shell

The pattern is matched against full command lines, and your own command contains it. The sign is exit code 144 and cut output. It can also kill another session's process. Find the process by its port:

```bash
lsof -nP -iTCP:<port> -sTCP:LISTEN            # who holds the port
kill $(lsof -nP -iTCP:<port> -sTCP:LISTEN -t)
lsof -nP -iTCP:<port> -sTCP:LISTEN            # check that it is free
```

On Linux, `ss -tlnp` also works. Killing the `npx next dev` parent can leave the `next-server` child alive with its old environment, so the last check matters. One Next.js server runs several processes, so count listeners, not processes.

### Parallel sessions race for the same free port

A scan is a snapshot. Every session that starts at the low end picks the same port. Take one from the middle of your range, and confirm it from the server's own log and its PID.

### Never pipe a long-running server into `head`

`head` exits, the server writes to a closed pipe, and requests hang while the port still looks open. Redirect to a file and read the file.

### `python3 -m http.server` handles one request at a time

A page with several autoplaying videos never loads them, with no error. Use a threaded server and raise the queue size, or some connections are reset:

```python
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
class Server(ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True
Server(("0.0.0.0", 8123), SimpleHTTPRequestHandler).serve_forever()
```

It does not support `Range`, so a large video cannot seek.

### A new tunnel URL loses saved browser state

`localStorage` belongs to the origin. A new tunnel or a new port is a new origin, so ratings, drafts and settings look deleted. Restart the server behind the same tunnel process.

### Browsers refuse some ports

Chromium blocks a fixed list with `ERR_UNSAFE_PORT`, while `curl` works. Ports that a dev server might use include 2049, 3659, 4045, 5060, 5061, 6000, 6566, 6665 to 6669, 6697 and 10080. Test a new port in a browser.

### A local tool must not hotlink a CDN for its core content

A "localhost" or single-file tool that pulls its essential assets (images, fonts, data) from a runtime CDN looks done in testing but renders **blank/broken the moment there's no internet or the network blocks that host** — and many networks are restricted. The localhost server itself keeps returning 200, so "it's offline" reads as a server problem when the real cause is dead external `<img>`/asset requests.

**Fix / discipline:** for any tool meant to be used locally or offline, bundle the core assets into the file. For a handful of small images, inline them as base64 data URIs (download once, build a `{url: dataURI}` map, resolve from it with the CDN as an unused fallback). Verify by blocking the CDN in the browser (e.g. `page.route('**host**', r => r.abort())`) and confirming 0 broken images — don't trust a render on a machine that happens to have connectivity.

## Browser and Playwright

Recipes for a full check are in `references/browser-testing.md`.

### A hidden tab draws nothing

When `document.visibilityState` is `hidden`, `requestAnimationFrame` stops, screenshots time out, timers slow down, `:hover` and `:focus` styles do not apply, and typed input can be lost. On macOS, a window that is fully covered counts as hidden. JavaScript still answers, so the page looks alive. Read `visibilityState` with every measurement. Use headless Playwright when the page needs no sign-in, because it reports `visible`.

### A probe reads the first match, not the visible one

When several states sit in the DOM and CSS shows one, `querySelector` returns the wrong one. Filter by computed `opacity`, `display` and `visibility`. When a probe and a screenshot disagree, test the probe on a case you know.

### The first screenshot after navigation is incomplete

Lazy images have not painted, and every status check still passes. Wait, scroll if needed, and capture again before you report something missing.

### A screenshot after a rebuild can show the old page

The browser may use its own cached document. Fetch the page with `cache: 'no-store'` and read that, or use a fresh browser context. A static server with no `Cache-Control` header makes this common.

### `fill()` does nothing before hydration

With `waitUntil: 'domcontentloaded'`, React has not attached its handlers, and the next render clears the field. `inputValue()` can still look right. Wait for a hydrated marker, then `click()` and `pressSequentially()`.

### Playwright dismisses dialogs by itself

A false "changes may not be saved" prompt passes every test. Count the events: `page.on('dialog', async d => { n++; await d.dismiss() })`, then assert `n === 0`.

### `waitForFunction` takes options as the third argument

`waitForFunction(fn, { timeout: 120000 })` passes the object to `fn` and keeps the 30 second default. Write `waitForFunction(fn, undefined, { timeout: 120000 })`.

### Fast key presses are dropped

Several presses with no wait between them can outrun an app's handler. Press one key at a time before you report an input bug.

### A long list of spec files can lose one

A run with many paths on the command line has skipped a file with no message. Compare `npx playwright test --list <args>` with the number you passed, or select by `--grep`.

### Two runs in one folder delete each other's artifacts

Both write `test-results/`, and one run's cleanup makes the other fail at `context.close()` with `ENOENT`. Give each run its own `--output`.

### `context.route` does not cover `page.request`

An API call through `page.request` skips the route, so pass the header on the call. The reverse trap is `extraHTTPHeaders`, which also sends your header to third parties and breaks their CORS preflight.

### `page.goto` with only a new hash does not reload

Start-up code does not run again, so a loop over `#a`, `#b`, `#c` captures the same state. Change the query string too.

### `deviceScaleFactor: 2` slows motion capture

A screenshot loop runs several times slower at double density. Use 1 for motion and 2 for stills. Encode each segment at its own measured rate. If you control the page, give it a `seek(frame)` function and capture frame by frame, so the capture speed does not matter.

### `playwright-cli` shares one browser daemon

A command that closes everything also closes the browser of every other session on the machine. Use a named session (`-s=<name>`), and never run a global close in shared work. `click` can report success and do nothing on some buttons. Check the resulting state, and call `el.click()` through `run-code` if needed. Its output and script paths must be inside allowed roots, so keep helper scripts in the project's `.playwright-cli/` folder.

### `vitest --maxWorkers=N` can run zero tests

When N is below the default minimum number of workers, the run stops at once. Pass `--minWorkers=1` too, and read the test count.

### `node --test <dir>` fails on Node 24

The folder is loaded as a module and the run ends with `MODULE_NOT_FOUND`. Pass a quoted glob: `node --test 'tests/*.test.mjs'`.

## Verification

### A check that examines nothing reports success

"Found 0 problems" and "tested nothing" print the same line. Print how many cases were examined, and fail when that number is zero. Show that the check detects one known bad case before you trust it. Several checks that share one selector are one check.

### An existence check needs a control that fails

A Supabase count query with `head: true` returns no error for a table that does not exist. Query an invented name in the same run. If that also "exists", the method is broken. Request a row instead: `select('*').limit(1)`.

### A background job's "exit code 0" can be wrong

Read the log for the real success line, or check the artifact, before you continue.

### Check that an edit is on disk

After a long pass of edits, grep each file for a marker of its change before you commit. For a scripted replacement, count the matches first: `str.replace` with no match does nothing and raises no error.

### A content security policy needs a check on the real domain

Ad and conversion scripts can behave differently by origin, so a preview host passes and production blocks a request. Run the check again after a domain move or a first launch.

### A substring match on a hostname is wrong

`"t.co" in referrer` is also true for `reddit.com`. Parse the host, then test equality or a suffix that starts with a dot. After you change a classifier, run it over every distinct value in the real data.

## CSS and Tailwind

### Tailwind v4 — utilities live inside cascade layers

Tailwind v4 generates every utility inside `@layer utilities { }`. Any CSS rule written outside a layer silently overrides every Tailwind utility, because un-layered rules beat layered ones at the cascade.

**Fix:** never write un-layered global resets. Use `@layer base { }` for resets, or rely on Tailwind's preflight.

```css
/* Wrong — overrides every Tailwind utility */
* { margin: 0; padding: 0; }

/* Right */
@layer base {
  * { margin: 0; padding: 0; }
}
```

### Global focus rings — use `:focus-visible`, not `:focus`

A rule like `input:focus { outline: 2px solid ... }` fires on **mouse click**, not just keyboard nav, so clicking any input draws the ring. Most visible as an ugly box hugging a custom radio/checkbox card on selection.

**Fix:** scope the focus ring to `:focus-visible` so pointer clicks don't trigger it; keyboard Tab still does. Keep inputs consistent with buttons/links on the same rule.

```css
/* Wrong — ring shows on mouse click too */
input:focus, button:focus-visible { outline: 2px solid var(--accent); }

/* Right */
input:focus-visible, button:focus-visible { outline: 2px solid var(--accent); }
```

Verify both paths in-browser: mouse click (no ring) AND Tab (ring present — accessibility preserved).

### `object-fit: cover` grids crop the subject, not just the edges

In a fixed-cell masonry/photo grid (`object-fit: cover` + `grid-auto-rows` / fixed aspect cells), every source whose aspect ratio differs from the cell is center-cropped. A **square (1:1) or landscape source dropped into a portrait-ish or landscape cell loses its top and bottom** — a head-up subject (a face looking up, a tall hat) renders **headless**. The file loads fine (`naturalWidth > 0`), there is no overflow and no console error, so automated "images render / no broken / no overflow" checks all pass while the composition is visibly broken — the kind of defect a human catches before a probe does.

**Fix / discipline:** when adding images to a cover-crop grid, screenshot the rendered grid and inspect **each tile's subject framing** — not only that the image loaded. Prefer sources whose aspect ratio is close to the cell's; for off-ratio keepers, set a subject-aware `object-position` (e.g. `object-position: 50% 25%`) or give that tile a matching cell span.

### Swapping a block element for `inline-flex` reflows its sibling beside it

Replacing a block-level element (e.g. a `<p class="blurb">`) with an `inline-flex` (or `inline-block`) box makes any following inline-level sibling — a link that is `display:inline-block`, for example — flow onto the **same line, to the right of it**, instead of stacking below. The old block forced a line break; the new inline box does not. No overflow, no console error: it just looks unbalanced (button floating beside a callout). This is desktop-only — mobile wraps so it looks fine and hides the bug.

**Fix / discipline:** if a replacement element must sit on its own line with following content below it, make it block-level — `display:flex` (centered via `max-width` + `margin:auto`), not `display:inline-flex`. Internal flex layout (tag + text, `flex-wrap`) is identical between the two; only the outer flow differs. Always screenshot the changed CTA/section at **desktop**, not just mobile — narrow viewports wrap inline elements and mask this.

### Global `.toolbar { grid-area: <name> }` leaks into a new sibling shell that reuses the class

Building a second top-level shell (e.g. a new route next to `/`) and reusing a low-level class like `.toolbar` for the new shell drags the OLD shell's `grid-area: toolbar` along — even though the new shell defines its own `grid-template-rows: auto auto 1fr` with no named areas. Result: child elements get placed into an implicit named-area grid (computed `grid-template-rows: 860px 0 0 0 40px`), the layout flips vertically (header at bottom, body on top), and there is no console error to point at.

**Fix / discipline:** scope-reset the inherited grid-area in the new shell — `.<new-shell> .toolbar { grid-area: auto; }` — OR namespace the class entirely (`.edu-toolbar`). The first is one line and preserves the toolbar's existing styles; the second is cleaner long-term. When a Next.js project ships one global stylesheet, any class on a page-shell descendant whose styles include `grid-area`, `grid-row`, or `grid-column` will conflict with any *other* shell that uses the same class without an override.

### A Tailwind utility with a missing token fails silently

The class is in the markup and absent from the stylesheet, so devtools looks right and the size is wrong. Restart the dev server after a config change, and assert the computed width, not the class name.

### A rule that loses or matches nothing gives no warning

Read `getComputedStyle`, not the source. Common causes:

- `.a .b` is a descendant and `.a.b` is one element.
- A media query adds no specificity.
- Each `:not(.x)` adds the weight of its argument.
- A reset such as `.scope p { margin: 0 }` outranks a single class. Write `.scope :where(p, ul) { margin: 0 }`.

Before you change a spacing number, check that the present number applies at all.

### An undefined custom property removes the whole declaration

`var(--typo)` with no fallback makes the property unset, with no warning. Grep for the token's definition before you use it. Keep internal tokens without a fallback, so a wrong name is visible.

### `max-width` includes its own value

`@media (max-width: 360px)` also applies at 360px, a common phone width. Put the bound below the size that you want to keep, and measure one size on each side.

### A `canvas`, `img` or `video` ignores `inset: 0`

Replaced elements keep their own size, so a canvas stays 300 by 150. Set `width: 100%; height: 100%` too.

### An inline SVG stretches in a flex column

`align-items: stretch` widens the element, and the art is centered inside it. Set `align-self: flex-start` or `flex: none`, and compare the measured width with the width that the `viewBox` gives.

### `margin: 0 auto` shrinks a grid or flex item

The auto margins take the free space and the item falls to its content width. Remove them from the item and center the container.

### An ellipsis needs a definite width

`min-width: 0` with `text-overflow: ellipsis` does nothing when an ancestor sizes to its content, such as a column with `align-items: flex-start`. The page then scrolls sideways. Give the box `width: 100%`.

### `line-clamp` needs wrapping

`-webkit-line-clamp` does nothing under `white-space: nowrap`. In a flex column, also set `flex: 0 0 auto`, or the item shrinks to one line.

### `height` on a flex item is only a suggestion

A `flex: 1` from another rule overrides it. Add `flex: none`.

### A high `z-index` does not help inside a stacking context

`transform`, `opacity` below 1, `filter` and `will-change` seal the children. Order the sibling layers, not the child. In the other direction, give a container with positioned children `z-index: 0`, or a child can paint over a modal. `elementFromPoint` does not see elements with `pointer-events: none`.

### Two sticky siblings overlap

Each stays stuck until the end of its containing block, not its grid row. Wrap each sticky element with the content that it travels beside.

### A sticky header covers anchor targets

Set `html { scroll-padding-top: calc(var(--nav-h) + 20px) }` once. A position check reports 0 and looks correct, so take a screenshot.

### `100vw` includes the scrollbar

A full-bleed element overflows on systems with visible scrollbars, and a Mac with overlay scrollbars hides it. Put `overflow-x: clip` on the page root. `hidden` breaks `position: sticky`.

### `visibility: hidden` blocks keyboard access

A control that appears on `:focus-within` can never get focus when it is `visibility: hidden`. Use `opacity: 0` alone, and test by calling `focus()`.

### `:active` also applies to every ancestor

A press effect on a pill moves the popover inside it between press and release, so the click misses. Exclude presses that come through the popover: `.pill:active:not(:has([class*='popover']:active))`.

### Text loses its space beside a `span` in a flex row

Each text run becomes its own flex item and its edge space collapses. Wrap the whole sentence in one `span`.

## React

### `onClickCapture` does not fire when a descendant's native handler calls `e.stopPropagation()`

React 17+ delegates synthetic events at the React root, in the **bubble** phase. A native `addEventListener('click', …)` attached to a descendant DOM node fires *before* the bubbling click reaches the React root — and if that native handler calls `e.stopPropagation()`, the native event never reaches the root, so React never dispatches any synthetic event (capture **or** bubble) to any ancestor. The result: an `onClickCapture` on a parent that you expect to intercept every click silently never fires for clicks inside that descendant. Fix: don't rely on a React capture handler as a backstop — fix the leaf handler instead (have its own click handler commit the action), or attach a true-native capture listener at `document`/`window` with `addEventListener('click', fn, true)` if you genuinely need an above-everything intercept. React's synthetic `e.stopPropagation()` also only stops *synthetic* propagation; to stop native bubbling from inside a React handler, use `e.nativeEvent.stopImmediatePropagation()`.

### A click is dropped when the element under the cursor is rebuilt between mousedown and mouseup

Chromium only fires a `click` when the mousedown and mouseup targets share a common ancestor. If a re-render replaces the element under the cursor between the two presses, there is no common ancestor and the browser dispatches NO click at all — the action is silently dropped and the only symptom is "I had to click twice." This happens when a render routine does `div.innerHTML = ''` then rebuilds child nodes on every hover/ghost re-render, so a hover landing mid-press orphans a few percent of clicks. Fix: make the volatile rendered layer ignore pointer events (`el.style.pointerEvents = 'none'`) so mousedown/up/click always target the STABLE container that carries the listeners. Safe whenever hit-testing is coordinate-based (compute coords + DOM hit-test) rather than dependent on a child being the event target — and it produces an EMPTY boundary trace (no handler fires), the signature that separates it from a handler-logic bug.

### React StrictMode double-invokes state updaters — keep them pure (or every action fires twice in dev)

`reactStrictMode` defaults to **true** in Next 13+ App Router. In dev (only), React intentionally double-invokes `useState`/`useReducer` updater functions to surface impurity. If an updater has side effects, they run twice — and if one of those side effects is *another* `setState`, the two invocations can both commit. Symptom: every keypress places TWO items. Root cause in one case: a `setState(prev => { const next = apply(prev); pushHistory(prev, next); return next })` whose `pushHistory` itself called `setState(next)` — a re-entrant update *inside* the updater. **Prod (StrictMode off) was unaffected** — but localhost dev previews show it, so it reads as a hard bug.

**Rule:** state updaters MUST be pure — no `setState`, no ref mutation that another path reads, no stateful id generation relied upon for the commit. If every caller already `return`s the new value, a nested `setState` is redundant → make the helper record-only. Verify any "add one" action by triggering it ONCE and asserting the count rose by exactly one (a Playwright probe counting the real elements catches it; unit tests of the pure reducer do not).

### StrictMode breaks an `isMounted` ref

In development, effects run mount, unmount, mount. A ref that is only cleared on unmount stays `false`, and every guarded `setState` is skipped. Set it on mount as well:

```js
useEffect(() => { mounted.current = true; return () => { mounted.current = false } }, [])
```

The same applies to any storage key that an effect writes: the second run reads what the first one left.

### A component declared inside a render remounts every time

`const Row = () => ...` inside another component is a new type on each render, so the subtree loses state and pointer events. Move it to module scope.

### A portal leaves the scope of your CSS variables

`createPortal(node, document.body)` takes the node out of the element that declares the tokens, so backgrounds and padding vanish. Portal into the element that declares them. `position: fixed` still works there, unless an ancestor has `transform`, `filter`, `perspective` or `contain`.

### `requestAnimationFrame` is not a clock

It stops in a background tab, and so does every save, sound or expiry that depends on it. Use it for pixels only. Compute deadlines from `Date.now()` on `visibilitychange`, and schedule audio on the `AudioContext` clock.

### A long-lived listener reads old state

A `keydown` listener with a narrow dependency list keeps old values. If the file already mirrors some state into refs, other sites probably still have the bug. Fix them all, at the callback's definition.

### A shortcut guard must allow sliders

`if (target.tagName === 'INPUT') return` also matches a range slider, which keeps focus after a click. Check whether the element takes typed characters.

### An image that fails before hydration never fires `onError`

Check on mount too: `if (img.complete && img.naturalWidth === 0) setFailed(true)`.

### A circular import passes the typecheck and fails at render

`Cannot access 'x' before initialization` often means that two modules import each other. Move the shared value to a third module. A lazy import hides the cycle and leaves it in place.

## Next.js

### Turbopack infers the wrong workspace root from a worktree path

A Next.js 16 app run from a git worktree (e.g. `.claude/worktrees/<x>/.../site`) fails at first compile: *"Next.js inferred your workspace root, but it may not be correct … files outside of the project directory will not be compiled."* Turbopack walks up for a lockfile and picks a parent above the app, so the page never serves (dev) or the build aborts.

Fix: pin the root in the app's `next.config.mjs`:

```js
import { fileURLToPath } from 'node:url'
const nextConfig = { turbopack: { root: fileURLToPath(new URL('.', import.meta.url)) } }
```

Deterministic regardless of checkout location; valid with `noEmit`/SWC builds. Pin this in any Next 16 app expected to run from a worktree.

### `next build` corrupts a live `next dev` server's `.next`

Running `npm run build` (or `next build`) while a `next dev` server is still serving the same directory overwrites `.next` with production artifacts. The dev server then can't resolve its own client chunks: symptoms range from a half-render (shell paints, dynamically-imported components never hydrate) to a hard `500` with `Error: Cannot find module './<NNN>.js'` showing the Next error overlay or a blank/white screen — and it is INTERMITTENT (only requests needing a clobbered chunk fail, so it comes and goes). Looks like a code regression; it's the clobbered `.next`. **This bites most often via a "just verify the production build" step run mid-session** — running `next build` as a verification while the session's own dev server is up is the exact trap.

A worse fingerprint of the same family: `GET /route` returns **200** but **every** `/_next/static/chunks/*.js` returns **404**, so the document title paints but `document.body.innerText` is empty and nothing hydrates — total blank page, not a half-render. A `next build` is not required to cause it: a stale/corrupted webpack pack cache (the dev log spews `PackFileCacheStrategy … doesn't lead to expected result` warnings) after a heavy merge + long-lived dev process produces the identical all-chunks-404 blank. Same fix — `rm -rf .next` + restart `next dev`. Confirm recovery by asserting a real rendered DOM node mounts and console errors are 0, not just that the route returns 200 (a 200 with 404'd chunks is the broken state).

Fix: never `build` against a dir with a live dev server. Sequence the production-build check BEFORE starting the dev server for the session, or stop the dev server first (or build in a separate worktree/port). If it already happened: kill the dev server's LISTEN process only (not the browser's ESTABLISHED connections that also show on `lsof -ti :<port>`), `rm -rf .next`, restart `next dev`, re-warm.

### `next dev` route table wedges after long HMR + eval cycles → `/api/*` returns 404

A long-running `next dev` process eventually loses its API-route registration after many file edits + HMR triggers. The route file still exists on disk and still compiles cleanly (the dev log shows `✓ Compiled /api/foo in 26ms`), but every subsequent POST returns 404 in milliseconds — far faster than a real handler would respond. The tell in the dev log is a `✓ Compiled /_not-found in 267ms (1523 modules)` line interleaved with the API hits; from that line onward, the route is gone. This recurs on long sessions that run 20+ request batches against the same route.

**Recovery:** stop the dev server, `rm -rf .next`, restart `next dev`. Route table rebuilds clean.

**Prevention:** for any session that mixes many file edits with batch evals against the same route, plan a mid-session restart at a clean checkpoint. Don't trust silence — verify with a real round-trip curl before declaring an eval result.

### A route file may export only handlers and config

A helper or type exported from `route.ts` fails the typecheck with `TS2344`, and `next dev` does not show it. Move it to a sibling module. Search the tests before you remove an export.

### A deleted route leaves type errors

`.next/types` keeps the old file, so the error count rises after a delete. Remove `.next/types/app/<route>` and check again.

### `metadata.icons` replaces the file convention

If you set only `apple`, the link for `icon.svg` disappears and the tab has no icon. Name `icon` and `apple` together.

### `Link` handles the click before a parent can

`next/link` starts navigation in its own handler, so a delegated handler above it is too late. Use a plain `<a href>` when a parent decides, and leave clicks with a modifier key to the browser.

### A script in `head` that edits a metadata link is overruled

React adds its own copy during hydration, so the page ends with both. Keep the links correct with a `MutationObserver`, or set them in `metadata`. Check with `next build && next start`.

### The App Router owns the `Vary` header

A `Vary` value from `next.config` or middleware has been overwritten on the response (seen on Next.js 14). Protect private pages with `Cache-Control: private, no-store`.

### A custom `distDir` edits `tsconfig.json`

Next.js adds its type paths to the file. Restore it before you commit.

### A tab from before a deploy shows "Application error"

The new build renamed the chunks, and the old tab asks for the old names. Reload first. Then crawl the routes in a fresh browser before you look for a bug.

### An open tab keeps the old module in development

If a fix does not show, confirm that the served chunk has it, then ask the user for a hard refresh.

## Node and npm

### Corrupted shared cache blocks `npm install`

A fresh worktree's `npm install` can fail repeatedly with `EACCES` / `EEXIST` on a file under `~/.npm/_cacache` (e.g. `npm error syscall rename … _cacache/tmp → _cacache/content-v2/…`). It persists across retries and is not a sandbox issue — the shared cache file is corrupted or contended by another concurrent npm.

Fix: install with an isolated cache dir so the bad shared cache is bypassed:

```bash
npm install --cache /tmp/npm-cache-<slug> --no-audit --no-fund
```

Don't waste cycles retrying the default cache or running `npm cache clean --force` (same permission wall). Common when multiple parallel worktree sessions install at once.

### `npx` from the wrong folder runs a different package

With no local copy, `npx` downloads the latest version and runs it. The signs are an unknown option that worked before, "This is not the tsc command you are looking for", or a different version in a banner. Put `cd <project> &&` in the same command. For a one-off tool, install it in a scratch folder and call `./node_modules/.bin/<tool>`.

### A parallel install leaves a truncated native binary

`Failed to load SWC binary ... extends beyond end of file` means an incomplete download, not a missing one. Compare its size with a good copy, and install again with a separate `--cache` folder. An install with `--silent` can exit 0 with an empty folder, so run `node_modules/.bin/<tool> --version`.

### TypeScript error counts are wrong while a file does not parse

One syntax error can hide the rest. Fix parsing first, then compare counts.

## Python

### `\n` inside a heredoc script becomes real text

In `python3 - <<'EOF'`, a replacement string can land in the file as a literal backslash and `n`, which turns the rest of a JavaScript line into a comment. Use triple-quoted text with real line breaks, and read the changed region.

### macOS `python3` can fail every HTTPS call

`CERTIFICATE_VERIFY_FAILED` against every host means that this interpreter has no certificate bundle. Test a well-known host first. Use the project's virtual environment, or pass `ssl.create_default_context(cafile=certifi.where())`. Test a failing scheduled job with the scheduler's interpreter.

### `python3 -I` also hides user packages

Use `-P` to read untrusted files. It keeps the script's folder and the current folder off the import path and still loads packages from `pip install --user`.

## Databases

### `ADD COLUMN ... DEFAULT` fills every existing row

Postgres gives the default to old rows too, at once and with no warning. To affect new rows only, add the column without a default, then `ALTER COLUMN ... SET DEFAULT`. Compare the number of rows touched with the number you meant.

### A migration and the code that reads it are one change

With `select *`, a removed column is only absent, so the page is wrong and nothing errors. If new code reads a new column, migrate first. If a change removes or renames something, ship the code in the same window. When local work and production share one database, a migration on a branch is a production change.

### Magic links fail on another device

Supabase's browser client uses PKCE and stores the verifier in a cookie. A link opened on a phone has none. Handle `token_hash` in the callback. Links from `admin.generateLink()` use a different flow, so they do not test this one.

### postgres.js encodes a JSON string twice

`JSON.stringify(x)::jsonb` stores a JSON string, because the driver serializes by the inferred type. Pass the object, or override the `json` serializer.

## LLM APIs and local models

### Reasoning tokens use the same budget as the answer

A long scratchpad cuts the answer off. The content is empty or ends in the middle of the JSON, `finish_reason` is `length`, and no error appears. Treat that as a failed call and log it. Turn reasoning off for long structured output, or raise `max_tokens` well above both.

### Reasoning can force the temperature

Anthropic extended thinking requires temperature 1, so a request with another value fails. Omit `temperature` when reasoning is on, and expect a tuned task to change.

### OpenRouter sends reasoning in two shapes

Read both `delta.reasoning` (a string) and `delta.reasoning_details[]`. Some models send neither. Skip stream lines that start with `:`, and buffer partial frames.

### A local reasoning model returns an empty answer

A larger budget does not fix it, because the model can spend all of it on thinking. Send `reasoning_effort: "none"` to Ollama's `/v1` endpoint, or `"think": false` to `/api/chat`. Test that `content` is not empty.

### A small model can list but not count

Ask for the items and count them in code. For classification, describe each category in plain words. Internal names mean nothing to the model.

## Documents

### A markdown fence tracker must use the fence length

A fence closes only on the same character, at least as long as the opener, with no language tag. A tracker that toggles on every marker inverts after the first four-backtick example.

### The pandoc table of contents is empty

`--toc` writes a Word field with no entries. Add `<w:updateFields w:val="true"/>` to `word/settings.xml`, so Word fills it on open. A LibreOffice PDF does not update the field.

### Hidden slides disappear in a PDF export

LibreOffice skips them, so page numbers no longer match slide numbers. Remove the `show` attribute on a copy first. Use `-env:UserInstallation=file://<tmp>` so that an old lock cannot block the run.

### `wc -w` counts table pipes as words

Use `sed 's/|/ /g' <file> | wc -w` for a document with tables.

## Audio

### smplr instruments + Tone.js routing — context-mismatch bug

Don't route smplr instruments through a `Tone.Channel`. smplr's internal node graph can't connect through Tone's `standardized-audio-context` wrappers and throws `"A value with the given key could not be found"` at construction time.

**Fix:** use native `GainNode` + `StereoPannerNode` for per-part routing. Keep `Tone.Transport` for timing.

```ts
const gain = ctx.createGain()
const panner = ctx.createStereoPanner()
gain.connect(panner)
panner.connect(ctx.destination)
// smplr instrument destination = gain (a real Web Audio node, not Tone-wrapped)
```

## Shell and operating system

### macOS permanently holds ports :5000 and :7000 (ControlCenter / AirPlay Receiver)

On macOS, `ControlCenter` (the AirPlay Receiver) listens on `*:5000` **and** `*:7000` whenever AirPlay Receiver is enabled (the macOS default). A dev server bound to 5000 either fails to bind or — worse — the browser silently hits Apple's AirTunes service and gets confusing `403`s. Never pick 5000 (or 7000) as a project's main port or any dev port. Confirm with `lsof -nP -iTCP:5000 -sTCP:LISTEN` (shows `ControlCe`). To actually free 5000: System Settings → General → AirDrop & Handoff → AirPlay Receiver → Off.

### The working directory persists, and a wrong one reports success

In Claude Code's main session, a `cd` stays in effect for the next Bash call. In a sub-agent it can reset between calls. A tool that leaves a worktree also moves you. Test runners in the wrong folder print `pass 0` or test another tree. Put `cd /absolute/path &&` in every command that depends on a folder, use absolute paths in scripts, and compare the test count with the count you expect. A background command starts in the session's original folder.

### `$?` after a pipe belongs to the last command

`tsc --noEmit | tail -5; echo $?` prints 0 for a failed typecheck. Redirect to a file and read `$?` directly. In bash, use `set -o pipefail` or `${PIPESTATUS[0]}`. In zsh, use `${pipestatus[1]}`, because the bash form is empty there.

### `grep -c` exits 1 on a count of zero

A clean count ends an `&&` chain with no message. Add `|| true`, or separate the steps.

### macOS has no GNU `timeout`

`timeout 240 <cmd>` fails with "command not found", and a pipe hides it. Use the harness's own timeout, or `gtimeout` from coreutils.

### zsh is not bash

When the harness runs zsh (common on macOS):

- An unquoted `$LIST` is one word. Use `${=LIST}`, or a file with `--pathspec-from-file` for `git add` and `git commit`.
- `declare -A` syntax differs, and `${!map[@]}` fails.
- A glob with no match stops the whole command, so `rm -f a_*.mp4 list.txt` deletes nothing. Use `find -delete`. Quote arguments such as `--include='*.py'`.
- A loop variable named `path` overwrites `PATH`.
- `"$name:refs/x"` applies a history modifier. Write `"${name}:refs/x"`.
- `echo ====` is an error that stops the line.

### macOS scripts run on bash 3.2

`mapfile`, `declare -A`, `${var,,}` and `|&` do not exist. Use a `while read` loop.

### An unquoted heredoc expands the body

`<<EOF` lets the shell replace `${...}` and backticks in your code, and the write still succeeds. Use `<<'EOF'`.

### `grep` and `rg` can be shell functions

In Claude Code's shell they can be wrappers, so `xargs rg` finds no binary, and a complex pattern can fail with an error that `2>/dev/null` hides. Use `command grep` or a Python script for bulk scans, and check the name with `type -t`.

### macOS and Linux `ps` and `find` differ

macOS `ps` has no `etimes`, so a wait loop on it never ends. Use `etime`. Before you start jobs again because a process count is 0, list the processes in a second way.

### macOS screen recordings have a hidden character in the name

The space before AM or PM is U+202F, so a typed name fails with "No such file". Use a glob.
