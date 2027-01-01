# Running Cantos in the cloud

Cantos is plain files plus a coding harness, so it runs anywhere your harness runs. In the cloud it keeps working when your laptop is closed, and you can reach it from your phone. The steps work for Claude Code, Codex and Antigravity. Where they differ, the step says so.

| Option | Choose it when | Trade-off |
| --- | --- | --- |
| **A. Your own server** | You want one always-on Cantos with scheduled jobs | You rent and look after a small Linux server |
| **B. A hosted session** (Claude Code on the web) | You want no server at all | Sessions work on a clone of your repo, so push the changes you want to keep |

Both start from **your own private copy** of this repo (README, Quickstart step 2). Your copy holds personal context, so never use a public one.

## A. Your own server

You need Ubuntu 20.04+ or Debian with at least 4 GB of RAM, and an account for your harness.

1. Create the server with any provider. Add your SSH key, and make a normal user with `sudo`. Do not work as root.
2. Connect, then clone your private copy. The key that signs you in to the server does not sign the server in to GitHub, so first give the server its own access: a [deploy key](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys) with write access, or a GitHub sign-in.
   ```bash
   ssh you@your-server
   git clone git@github.com:YOUR_USERNAME/cantos-private.git cantos
   cd cantos
   ```
3. Install what is missing. Add `codex` or `antigravity` to this command and the next one if you do not use Claude Code.
   ```bash
   tools/cantos/cloud_setup.sh install
   ```
   For Codex, sign in now: turn on device code sign-in in your ChatGPT security settings, then run `codex login --device-auth`.
4. Start Cantos and open it. Claude Code and Antigravity ask you to sign in here. The server has no browser, so open the login URL on your own computer and paste the code back.
   ```bash
   tools/cantos/cloud_setup.sh start
   tmux attach -t cantos
   ```
5. Say "set me up". The first-run interview works the same as it does on a laptop.

Press `Ctrl-b`, then `d`, to disconnect and leave Cantos running. Run `tmux attach -t cantos` to come back.

### Use it from your phone

**Any harness:** connect with an SSH app on the phone, then run `tmux attach -t cantos`. You see the same session.

**Claude Code** also has Remote Control, which shows the session in the Claude app or a browser:

```bash
tools/cantos/cloud_setup.sh remote
tmux attach -t cantos-remote
```

Use `start` or `remote`, not both at once, because two sessions would edit the same files. Accept the prompts once. Claude Code then shows a link, and the space bar shows a QR code. Remote Control needs a claude.ai sign-in, not an API key. If you are already in a session, type `/remote-control` instead. Details: [Remote Control](https://code.claude.com/docs/en/remote-control).

### Run jobs on a schedule

One cron line starts `tools/cantos/scheduled_tick.py` every five minutes, and that script decides what is due. Each job is a row in its `JOBS` list. A job whose time passed while the machine was off still runs later that day, and a job that fails gets one retry.

1. Set the timezone and make sure cron runs (this example is New York):
   ```bash
   sudo timedatectl set-timezone America/New_York
   sudo systemctl enable cron
   sudo systemctl restart cron
   ```
2. Add a job to `JOBS`. This one writes a plan at 07:00 each weekday:
   ```python
   ("plan", [0, 1, 2, 3, 4], ["07:00"],
    agent("Read context/work.md and write today's plan to logs/today.md")),
   ```
   For another harness, add `harness="codex"` or `harness="antigravity"` inside `agent(...)`. Start that harness in the folder by hand once first, and trust the folder and its hooks. An untrusted Codex run gets no context and no guards.
3. Run the job's command by hand once, signed in as the same user. The job uses that user's sign-in.
4. Add this line with `crontab -e`:
   ```cron
   */5 * * * * cd "$HOME/cantos" && python3 tools/cantos/scheduled_tick.py >> logs/cantos/tick.log 2>&1
   ```

- The first tick marks the earlier times of that day as done, so nothing fires all at once.
- Nobody is there to approve a prompt, so give a job few permissions. `agent(..., tools="Read,Write")` is the default for Claude Code. Leave out anything that sends or deletes.
- Each job writes to `logs/cantos/<name>.log`. A job that fails twice appears in the health check at your next session start. To get a message too, set `CANTOS_NOTIFY_CMD` in the crontab to a command that reads text on stdin.
- On a Mac the same cron line works, but macOS blocks cron from `~/Documents` and `~/Desktop` until you give it Full Disk Access. Keep the clone outside them.

### See a local preview

Do not open the preview port to the internet. Forward it over SSH from your own computer, then open `http://localhost:3000` (change the number if your preview uses another port):

```bash
ssh -L 3000:localhost:3000 you@your-server
```

### Keep it safe

- Sign in with SSH keys only, and turn off password login.
- Open no inbound port except SSH. Nothing in Cantos needs one.
- Keep API keys in environment variables or a gitignored `.env`, never in a tracked file.
- Commit and push often. The server is a copy, and your private repo is the backup.
- Do not let two machines edit at once. Pull before you start, and push when you stop.
- Run the tick on one machine only, or every job runs twice.

## B. A hosted session, no server

These steps are for Claude Code on the web. Other hosted agents may work too, but they were not tested.

1. Run the first-run interview on your computer first, so `context/` is filled in. Commit it and push to your private repo.
2. Open [claude.ai/code](https://claude.ai/code) and connect GitHub. Install the Claude GitHub App on that repo.
3. Choose the repo and send a message. Cantos routes the request as usual.
4. Ask it to commit and push what you want to keep, then merge that branch.

Gitignored files, such as your raw writing samples and `.env`, are not in the clone. Set keys in the [cloud environment](https://code.claude.com/docs/en/cloud-environments) instead. Details: [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web).

## Problems

| Symptom | Fix |
| --- | --- |
| A job's log says it could not start | The harness is not on the job's PATH. Use the full path that `command -v claude` prints |
| The session is gone after a reboot | tmux does not survive a reboot. Run `cloud_setup.sh start`, then resume your last session (`/resume` in Claude Code) |
| The install is killed on a small server | It probably ran out of memory. Use 4 GB or more, or add swap |
| A job runs at the wrong hour | Check `timedatectl`, then restart cron |
| Antigravity has no `auto` mode on Ubuntu 24.04 | Ubuntu blocks the sandbox it needs. See `references/gotchas.md` |
