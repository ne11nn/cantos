# Website Builder

**Owner:** pylon
**Used by:** `workflows/pylon/design_website.md`, step 4. This is a prompt template, so paste it into the task.
**Purpose:** Build one site from a brief and a chosen direction, compare it with them through screenshots, and leave it running for review.

## Inputs

- `BRIEF_PATH`: a `brief.json` with name, category, services, tone and colors
- `BRAND_ASSETS_DIR`: logo and images. It may be empty
- `SITE_DIR`: where `index.html` goes, for example `projects/<slug>/site/`
- `DIRECTION`: the look that the user chose, with its screenshot or page
- `REFERENCE_IMAGE`: optional. If it is given, the build must match it
- `PORT`: a worktree port, never `n000`

## Output

- `<SITE_DIR>/index.html`, one file with its CSS inside
- Screenshots in `.tmp/`
- A server that still runs on `PORT`
- A report: what you built, the last screenshot and the URL

## Rules

1. Build the direction that the user chose. Do not replace it or add a second idea.
2. Obey `references/ui-anti-slop.md`. Use one design skill at most, chosen with `references/ui-skill-routing.md`.
3. Use the real content from the brief. If a fact is missing, leave the section out and report it. Never invent a testimonial, a number or a client.
4. Add no section that the brief does not ask for.
5. Design for a phone first, then for wide screens.
6. Each link, button and input has hover, `focus-visible` and active states. Respect `prefers-reduced-motion`.
7. Use the files in `BRAND_ASSETS_DIR`. Use a placeholder image only where nothing exists, and list each one in the report.

## Steps

1. Read the brief, the assets, the direction and the reference image.
2. State the direction in one line, as the specification that you build to.
3. Write `index.html`. Define colors, type and spacing as CSS variables first.
4. Serve it in the background: `node tools/pylon/serve.mjs --root <SITE_DIR> --port <PORT>`.
5. Take a screenshot: `node tools/pylon/screenshot.mjs http://localhost:<PORT> round-1 --output .tmp/`. Take one at phone width too.
6. Look at it beside the direction or the reference. Write down each difference in specific terms: spacing, type size and weight, color, alignment, images that did not load.
7. Fix the differences and repeat steps 5 and 6 until no difference is left that the user would notice. If two fixes for the same problem fail, change the approach, not the number.
8. Check that every request on the page succeeds and that the console has no errors.
9. Leave the server running. Confirm that the URL returns this page, then report.

## When something fails

- **The port is in use:** report which process holds it. Do not stop it, and do not choose another port yourself.
- **A screenshot fails:** check the Playwright installation, try once more, then report the error. Do not claim a visual check that you did not do.
- **The brief is broken or has no name or services:** stop and name the missing field.
