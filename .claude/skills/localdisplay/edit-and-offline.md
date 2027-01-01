# localdisplay: edit mode and offline

## Edit mode (the user edits on the page)

When the user wants to EDIT the text rather than type it elsewhere ("let me edit it in localdisplay"), serve the real file with `server.py` instead of `http.server`, so their saves land in that file and no copy can drift:

```bash
python3 .claude/skills/localdisplay/server.py --file <repo path> --edit [--markdown] --port 4321 &
```

- The page shows an **Edit** button: it opens a textarea, autosaves 0.7 s after they stop typing (Cmd+S or Ctrl+S saves now, Esc leaves edit mode), and keeps following outside changes while nothing is unsaved.
- Saves are atomic and hash-guarded. If the file changed since the page last read it, the save is refused with 409 and the page offers **Keep mine** / **Load latest**, so neither side's work is lost silently.
- `--markdown` renders `# heading`, a paragraph that is wholly `**bold**` as a small cue label, and inline `**bold**` / `*italic*`. Use it for a markdown file such as a script with cues. Leave it off for transcription text, where the plain-text rule in `SKILL.md` holds.
- Their saves are uncommitted edits to a repo file. Read that file again before you rewrite it, since their version is the baseline.
- `--page <html>` serves a custom page at `/` that uses the same `/text.md` and `/_config` contract, for a layout the plain page cannot give (for example one card per slide for presenter notes). Keep such a page simple. A page someone will present from also needs an offline copy: put the text in a script file loaded with `<script src>`, since `fetch` is blocked on `file://`, and make it again whenever the text changes.
- The port check in `SKILL.md` (Start it) applies.

## Keep it up after the session (a closed terminal, no network)

**Mac.** Run the server under launchd rather than `nohup`. Serve from OUTSIDE `~/Documents`, `~/Desktop` and `~/Downloads`: macOS privacy protection can stop a launchd process reading those folders, and the server then answers 404 for files that are on disk.

```bash
L="$HOME/.cantos-localdisplay"; mkdir -p "$L"
cp .tmp/localdisplay-<slug>/index.html .tmp/localdisplay-<slug>/text.md "$L/"
launchctl remove com.cantos.localdisplay 2>/dev/null
launchctl submit -l com.cantos.localdisplay -- /usr/bin/python3 -m http.server 4321 --bind 127.0.0.1 --directory "$L"
```

Stop it with `launchctl remove com.cantos.localdisplay`.

**Linux.** The `nohup` start in `SKILL.md` normally survives a closed terminal. Copy the two files to a folder outside `.tmp/` first if the repo may be cleaned.

Every update then writes the copied `text.md` as well. The page needs no network, but it does not survive a restart of the machine. Leave it running at `/wrap` while the user still needs it.
