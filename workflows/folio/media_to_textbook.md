# Workflow: Media to Textbook

**Owner:** folio · **Accessible by:** all

Turns a folder of mixed material (lecture videos, PDFs, slides, notes, or a website) into one faithful book that teaches it, as a PDF or DOCX.

**Use it when** the material is too large to read in one pass and the user wants one readable document. For one file, convert it. For a short overview, summarize it.

Use only material that the user may copy, and keep the result private unless they have the rights to share it.

## Principle

Scripts do the mechanical work: transcripts, text extraction, rendering. Sub-agents do the reasoning: one file, one outline, one chapter at a time. Check each stage before you start the next. If your harness has no sub-agents, do the items one after another.

## Stages

1. **Set up.** Create `projects/<name>/`. Before anything else, add the source media and the large intermediate files to `.gitignore`. Install what you need: `ffmpeg`, a whisper.cpp build, Poppler (`pdftotext`, `pdftoppm`), and in a virtual environment `python-docx`, `python-pptx`, `markdown` and `weasyprint`. Test the transcriber and the PDF renderer on one small file.

2. **Extract with scripts.**
   - Video and audio: make a 16 kHz mono WAV, then transcribe it. On long recordings, whisper can repeat one phrase until the end and lose the rest. Turn on voice detection and stop it from using earlier text:
     ```bash
     ffmpeg -i <in> -ar 16000 -ac 1 -c:a pcm_s16le <out>.wav
     whisper-cli -m <model.bin> -f <out>.wav --max-context 0 --vad --vad-model <vad.bin> -otxt -osrt -of <out>
     ffmpeg -i <in> -vf "select='gt(scene,0.4)'" -vsync vfr frames/%04d.png
     ```
   - PDF: `pdftotext -layout` for text, and `pdftoppm` for page images.
   - Office files: `python-docx` or `python-pptx`, and the images inside the zip.
   - Website: count how much text a plain fetch gives. A JavaScript site may give none, so read its source data or render it. Measure the coverage before you spend any effort on writing.
   - Write `manifest.json` with the real path of each extracted file, and check that each path exists.

3. **One note per source, in parallel.** Each agent reads one transcript and about a dozen of its frames, or one document with its pages. It writes `md/<file>.md`: summary, key ideas, what the slides show with frame names, and the cleaned full text. It returns one line.

4. **Outline.** One agent per part designs the chapters. Combine them in `outline.json`, which maps each chapter to its sources. Check that every source is used.

5. **Chapters, in parallel.** A writer reads its sources and teaches all of it in connected prose. It rebuilds key frameworks as tables, copies the frames that it cites into `build/figures/`, and keeps each exercise word for word. A reviewer then checks the chapter against the sources.

6. **Assemble with a script.** Title page, contents, parts, chapters, glossary. Render to HTML and then PDF with `weasyprint`, or to DOCX with pandoc. Check the page count, the page numbers in the contents and the figures, and look at some pages as images.

7. **Audit.** Show that every source is in the book. Commit the notes, the scripts and the book, never the source media.

## Rules

- **Large results go to files.** An agent writes its file and returns one line. Do not force a structured return on an agent that reads a lot, because that step can fail after the work is done.
- **Run about five heavy agents at a time.** More can hit a rate limit together. Make every stage skip what exists, so a second run fills only the gaps.
- **Check the file before you run a failed agent again.** It often wrote the file before the error. Look for a full ending and for figures that exist.
- **Faithful means the same ideas, examples and order.** Do not improve on the source.
- **Take facts from the source, not from the brief.** Speaker, title and topic can change from one session to the next. Never put a name in the assembly script.
- **If you split a transcript by key phrases,** search each phrase only after the last one, and give each part a minimum length. Tell the writer that the outline leads and the transcript supports.
- **For a translation,** write one glossary first and give it to every writer.
- **Check AI tells in the writer's own prose only,** not in quotes or in text from the slides.
