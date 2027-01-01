---
name: localdisplay
description: "Serves text as a large, auto-updating page at http://localhost:4321, to split-screen with the place the user types it. Use for /localdisplay, 'put that on the display', or when the user will hand-type text you produced into a document, a form or an application field. After a revision, write the file again and the page updates on its own. Not for a visual summary (localsummary)."
argument-hint: "[the text, or a path to the file holding it]"
user-invocable: true
---

# localdisplay

A page at **http://localhost:4321** showing the text the user is transcribing. They split-screen it
with wherever they type. The page polls `text.md` every 1.2s, so a rewrite appears without them
touching anything. Never ask them to refresh.

## Start it

Each piece gets its own directory, so that two sessions never write over each other. Write the text
with your harness's file-write tool, or with a shell heredoc whose end marker does not occur in the text.

```bash
D=.tmp/localdisplay-<slug>; mkdir -p "$D"
cp .claude/skills/localdisplay/page.html "$D/index.html"
# now write "$D/text.md": the text, exactly as the user should type it
lsof -nP -iTCP:4321 -sTCP:LISTEN     # Linux without lsof: ss -ltnp 'sport = :4321'
```

If the last line lists no listener, the port is free:

```bash
nohup python3 -m http.server 4321 --bind 127.0.0.1 --directory .tmp/localdisplay-<slug> >/dev/null 2>&1 & disown
```

**Check that the page is yours, at the start and on every update.** Another session may hold the port. Fetch `http://127.0.0.1:4321/text.md` and compare it with what you wrote.

**If 4321 holds another live piece, leave it alone and serve yours on the next free port.** To see which folder the old server serves, read the `--directory` argument in `ps -o args= -p <pid>`. A relative path starts at the server's working directory (`readlink /proc/<pid>/cwd` on Linux, `lsof -a -d cwd -p <pid>` on a Mac). Without that argument it serves the working directory. Only if that folder is gone is the server a leftover: stop it by PID and use 4321.

**If the harness runs on another machine** (a server, a cloud session), `localhost` there does not open in the user's browser. For a server reached by SSH, give the forward command with the URL: `ssh -L 4321:127.0.0.1:4321 <host>`. If no forward is possible, put the text in the chat instead.

Never put private or unpublished text on a public tunnel unless the user asks for a link.

Then give the URL on its own line.

## Update it

Only `text.md` changes. Never restart the server, never re-copy `index.html`, never hand over a new URL.

## Rules

- **`text.md` holds exactly what the user types and nothing else.** No headers, no "Draft 2", no word-count
  note, no commentary, no `---`. Anything in that file is something they have to read past. Talk to them
  in the terminal; the page is the artifact.
- **The one exception: text bound for more than one place gets a placement line before each block.**
  When blocks land in different spots of a document (form answer boxes, appendices, one-sentence swaps),
  put a paragraph starting `>>> ` before each block naming the section and the action ("PART III,
  METHOD. Replace everything in the answer box."). A one-sentence swap quotes the old wording in the
  marker line and gives the new wording as its own paragraph. A paragraph-number map in the terminal
  is not enough.
- **Blank lines separate paragraphs.** That is the only formatting the page reads. Single newlines
  are preserved inside a paragraph, so line-broken things (verse, a list) stay intact.
- **Markdown is not rendered.** `**bold**` shows as asterisks. Write plain.
- **Once the user has typed from the page, their document is the source, not `text.md`.** People edit while they type, and a regenerated page would have them retype over their own changes. Before you revise the same piece again, read their live copy (an export, or ask them to paste it) and diff it. Then deliver the revision as a where-and-what list of Find/Replace pairs.
- **Check every quoted "Find" phrase by script against a fresh read of the live document, right before each serve.** Each one must occur exactly once. A shared document changes under you, and then an anchor is gone.
- **Split the transcription up if it is long.** A click on a paragraph dims it once typed, so
  paragraph breaks are the place-keeper. A 400-word wall of one paragraph loses that.

## Edit on the page, or read it offline

When the user wants to edit the text on the page, or to read it after this session ends, read `edit-and-offline.md`.

## Stop it

Leave it running for the session; it costs nothing.

At `/wrap`, stop the server that this session started. Find it with `lsof -nP -iTCP:<port> -sTCP:LISTEN -t`,
check with `ps -o args= -p <pid>` that it serves your directory, then `kill <pid>`.

**Unless the user is still typing from it.** Then say in one line that it is still running and give
the kill command. Never kill a page they are reading from.

## What the page does

The header shows a live dot (flashes on update), the word count, and A-/A+ (the size persists in
localStorage). Click any paragraph to dim it as you type it out. Light and dark follow the system.
Source: `page.html` in this directory. Edit it there, not in `.tmp/`.
