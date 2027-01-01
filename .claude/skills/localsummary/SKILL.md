---
name: localsummary
description: "Builds one easy-to-digest visual page of finished work, results or open choices in the project's own style (real pictures, icons, buttons, the user's next steps, extras in closed dropdowns) and gives a link that opens on their device. Use for /localsummary, 'localhost summary', 'localhost the decisions', 'make a summary page'. Not for text the user types elsewhere (localdisplay)."
argument-hint: "[what to summarize. Empty means the work of this session]"
user-invocable: true
---

# localsummary

One page the user reads in about two minutes. **They should know what matters about 90% well without opening anything. The rest waits in a closed dropdown.** It is easy to digest, never an information dump. Put the useful facts in the open part: the numbers, the reason behind a change, how it was tested. Add them as pictures, tiles and short lines, not as longer paragraphs.

Use `localdisplay` instead when the user will type the text somewhere else. The same rules hold for a decisions or review page.

```bash
S=.claude/skills/localsummary/summary.py
python3 $S new <slug> --theme <project>          # prints the page folder. No theme yet? Step 3 first
python3 $S shot <slug> <url> <name> [--desk]     # clean picture of a live page into img/<name>.jpg
python3 $S start <slug>                          # serves it on this machine
python3 $S check <slug>                          # must print PASS
python3 $S files <slug>                          # file list for the artifact tool (step 6)
python3 $S dress <slug> --theme <project>        # copy the kit and theme again after you change them
python3 $S stop <slug>                           # `list` shows every page
```

## Steps

1. **Pick the 90%.** Topic: `$ARGUMENTS`, or this session's work if empty. Write down the result in one line, what changed, what only the user can do, and what happens next. Everything else (tests, reasons, IDs, small fixes, how to undo) is an extra. Re-check each fact in its source now. Do not copy it from an old message.
2. **Get real pictures** of the live thing, on the screen size the user cares about. A mock-up or a test copy is labelled as one. For before and after, both pictures show the same moment, so only the change differs. The old version is gone? Use an old picture from the repo, or leave the switch out. Work that changes music or sound also gets sound: one card per request, with a Before button and an After button that play the real result. Nothing to photograph (research, admin)? Use a chart, the source itself, or the project's own art.
3. **Use the project's style.** `themes/<project>/` holds `theme.css` (colours, font, radius, the project's own marks), `assets.txt` (repo files to copy: `<repo path> <name in the page>`) and any font file the repo does not have. No theme yet: read the project's real tokens, logo and fonts, make the folder, and commit it. `plain`, the one theme that ships, is for work with no visual identity. The headline and one visual idea come from the project, so two projects never look like one template. The colour, font and radius names that a theme can set are on the `:root` line of `kit.css`.
4. **Fill in `index.html`.** Replace every `[[ ]]`. The parts come in this order. Delete the ones you do not need.

   | Part | Holds |
   | --- | --- |
   | hero | The result in a few words, 1 or 2 sentences, 1 or 2 buttons, one picture |
   | glance | 3 or 4 facts with an icon |
   | cards | A picture first, a title, one line. `data-flip="before,now"` adds the switch, and any two labels work |
   | todo | The user's jobs, with a tick, a copy button for any text they must paste, and a link to the exact page |
   | dates | What comes next, and who does it. No dates? Use first, then, later |
   | more | Closed dropdowns with an icon |

   Words: plain English (`.claude/rules/communication-style.md`), 14 words or fewer on a card, one name for one thing, no IDs or file paths outside a dropdown. **Anything the user must do, or could lose by not knowing, stays in the open part**: a condition, a cost, a failure, a step of a job.
5. **Check, then look.** `check` presses the buttons on three sizes and fails above 600 visible words, a block over 32 words, a dead picture, a copy button that copies nothing, a page that is too wide, or starter words. Passing is not enough: open the `check-*.png` files and look at each one. For a page about more than a small change, give one fresh reader (a sub-agent, if your harness has them) the page and the sources, and ask what is wrong or unclear.
6. **Give a link that opens.** On the user's own computer that is the `localhost` address. **When the harness runs on a server or in the cloud, never give a `localhost` address: it cannot open on their device.** There, use the first that works:
   - A tool in your harness that publishes a private page (in Claude Code, the artifacts tool), with the list from `files`. Update the same page later, so the link stays.
   - An SSH port forward, if the user reaches the server by SSH: `ssh -L <port>:127.0.0.1:<port> <host>`.
   - `start <slug> --link` opens a public Cloudflare link (needs `cloudflared`) and prints it only after it opened from outside.

   Put the link on its own line with one or two sentences. Do not repeat the page in the terminal.

## Rules

- **Anyone who has a Cloudflare link can open the page.** No customer names or emails, passwords or keys on any page. Private details never go on a `--link` page.
- Pages live in the main checkout's `.tmp/localsummary/` and are thrown away. A page is a view: its facts must already be in the project's own files.
- Stop the page when the user has a published link, or at `/wrap`. Leave it up only while they still read it, and tell them so.
- `check` and `shot` need Node and Playwright. They use a copy in `~/.local/share/localsummary`, or one they find in a project. If there is none, they print the install command. No Node on this machine: skip `check`, open the page yourself on a wide and a narrow screen, press every button, and say that the automatic check did not run.
