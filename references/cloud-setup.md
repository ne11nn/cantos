# Running Cantos in the cloud

Cantos is plain files plus Claude Code, so it runs anywhere Claude Code runs. In the cloud it keeps working when your laptop is closed, and you can reach it from your phone.

| Option | Choose it when | Trade-off |
| --- | --- | --- |
| **A. Your own server** | You want one always-on Cantos with scheduled jobs | You rent and look after a small Linux server |
| **B. Claude Code on the web** | You want no server at all | Sessions work on a clone of your repo, so push the changes you want to keep |

Both start from **your own private copy** of this repo (README, Quickstart step 2). Your copy holds personal context, so never use a public one.

## A. Your own server

You need Ubuntu 20.04+ or Debian with at least 4 GB of RAM, and a Claude subscription.

1. Create the server with any provider. Add your SSH key, and make a normal user with `sudo`. Do not work as root.
2. Connect, then clone your private copy. The key that signs you in to the server does not sign the server in to GitHub, so first give the server its own access: a [deploy key](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys) with write access, or a GitHub sign-in.
   ```bash
   ssh you@your-server
   git clone git@github.com:<your-username>/cantos-private.git cantos
   cd cantos
   ```
3. Install what is missing, then start Cantos.
   ```bash
   tools/cantos/cloud_setup.sh install
   tools/cantos/cloud_setup.sh start
   tmux attach -t cantos
   ```
4. Sign in. The server has no browser, so open the login URL on your own computer and paste the code back.
5. Say "set me up". The first-run interview works the same as it does on a laptop.

Press `Ctrl-b`, then `d`, to disconnect and leave Cantos running. Run `tmux attach -t cantos` to come back.

### Use it from your phone

```bash
tools/cantos/cloud_setup.sh remote
tmux attach -t cantos-remote
```

Use `start` or `remote`, not both at once, because two sessions would edit the same files. Accept the prompts once. Claude Code then shows a link, and the space bar shows a QR code. Remote Control needs a claude.ai sign-in, not an API key. If you are already in a session, type `/remote-control` instead. Details: [Remote Control](https://code.claude.com/docs/en/remote-control).

### Run jobs on a schedule

`claude -p` runs one prompt and exits, so cron can start it. Cron uses the server's clock, so set your timezone first (this example is New York), then make sure cron is running:

```bash
sudo timedatectl set-timezone America/New_York
sudo systemctl enable cron
sudo systemctl restart cron
crontab -e
```

This example writes a plan at 07:00 each weekday. It uses full paths because cron does not read your shell profile. Check yours with `command -v claude`.

```cron
0 7 * * 1-5 cd $HOME/cantos && flock -n /tmp/cantos-plan.lock $HOME/.local/bin/claude -p "Read context/work.md and write today's plan to logs/today.md" --allowedTools "Read,Write" >> $HOME/cantos-cron.log 2>&1
```

- `flock -n` skips a run while the last one is still going.
- `--allowedTools` lists the tools the job may use without asking. Nobody is there to approve a prompt, so keep the list short and leave out anything that sends or deletes.
- Run the command by hand once before you schedule it, signed in as the same user. The job uses that user's Claude sign-in.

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
- Run each scheduled job on one machine only, or it runs twice.

## B. Claude Code on the web

1. Run the first-run interview on your computer first, so `context/` is filled in. Commit it and push to your private repo.
2. Open [claude.ai/code](https://claude.ai/code) and connect GitHub. Install the Claude GitHub App on that repo.
3. Choose the repo and send a message. Cantos routes the request as usual.
4. Ask it to commit and push what you want to keep, then merge that branch.

Gitignored files, such as your raw writing samples and `.env`, are not in the clone. Set keys in the [cloud environment](https://code.claude.com/docs/en/cloud-environments) instead. Details: [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web).

## Problems

| Symptom | Fix |
| --- | --- |
| `claude: command not found` in cron | Use the full path that `command -v claude` prints |
| The session is gone after a reboot | tmux does not survive a reboot. Run `cloud_setup.sh start`, then type `/resume` |
| The install is killed on a small server | It probably ran out of memory. Use 4 GB or more, or add swap |
| A job runs at the wrong hour | Check `timedatectl`, then restart cron |
