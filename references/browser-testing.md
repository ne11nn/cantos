# Browser Testing

The recipes behind pylon's Visual Verification Gate (`.assistants/pylon/pylon.md`). Read the quick rules before you verify any UI. The rest is a lookup, so search it by symptom. Tool quirks are in `references/gotchas.md` → Browser and Playwright.

## Quick rules

- **Sizes.** The user's real screen and pixel density, a half-width window, a phone (390x844 at density 3), and both sides of any breakpoint that the change touches. Ask once for the screen size and record it in `context/work.md`.
- **Launch headless and muted,** with `args=['--mute-audio']`. A headless page still plays sound.
- **Load the real URL and assert zero failed requests.** A `curl` 200 or an empty console does not show that the page rendered.
- **Pair every assertion about an overlay with a look at the screenshot.** `is_visible()` passes on a clipped or unpainted element.
- **Measure what you can.** Read text, color and geometry from the DOM, not from an image.
- **Open what is closed.** Check popovers, menus and states that wait for the network, not only the page at rest.
- **Hover first, then click,** as a user does.
- **A local dev server can write to production data.** Click only a row that your test made, by its own ID.
- **Zero assertions is a failure.** Exit non-zero when nothing was checked.
- **Run signed out as well as signed in** when the behavior depends on the account.
- **Never run `next build` against a live `next dev`.** Run the build after the browser checks.
- **Stop a test server by the PID on its port,** never by name. A server that you gave to the user stays up until they are done. Use another port for your own debugging.
- Leave no test screenshots in the repo.

## A visibility check is a claim about the DOM

`is_visible()`, `toBeVisible()` and an element count cannot see that a parent clipped the element, or that its background never resolved. Both happen to popovers: `overflow: hidden` on a parent cuts them off, and a portal to `document.body` loses the custom properties that gave them a background.

Take the screenshot in the same run as the assertion and open it. If that is not practical, compare the element's `getBoundingClientRect()` with the box of its clipping parent, or compare its computed `backgroundColor` with a known good value. `rgba(0, 0, 0, 0)` on a surface that should be opaque is the sign.

## Check the whole interaction

A page can compile, look right and pass a keyboard test, and still feel broken because nothing shows that it can be clicked. Hover and assert that the hover state appears. Then click and assert the result. If the user says that something is missing while your tests pass, fix the test and the interface.

## A change to shared structure affects everything on it

"Unchanged" is an assumption to test. When you change a shared data shape or component, exercise each part that depends on it, on the new structure. A merge of shared files needs the same check even when each branch passed alone.

## Timing and drag bugs

If a click or drag bug is intermittent and the unit tests pass, the cause is in the real event and render path. Drive real mouse events many times with Playwright. Read live state, not debounced storage. Log at component boundaries, so that the evidence names the layer before you fix it.

**If a fresh page does not reproduce the user's bug, look at the user's data.** Read their saved state (local storage, or their rows) before you try more scenarios.

## Tests that write

A script that clicks is not read-only, even when its purpose is to measure.

- Create a throwaway row, and put its ID in every selector. Never use `.first()`.
- After the run, count the rows that carry the field you write, in the unfiltered table. Fail if the count differs from what you made.
- Delete the row, and prove that it is gone in the same table. A view of open items does not show a row that is only marked done.
- The other safe way is to intercept every request that is not a `GET`. The stub must return what the client counts as success. `{}` can send the client down its error path, and the result looks like a product bug.

## States that wait

It is easy to list every popover. It is easy to forget the state that appears after the server answers. For each such surface, stub the response, drive the page to that state, and run the same checks again. Layouts often overflow only there.

## Measure the text, not its box

Alignment complaints are about letters. An element's box includes padding, line height and borders. Use a range over the text:

```js
const r = document.createRange(); r.selectNodeContents(el); r.getClientRects()
```

To fix a misalignment, give the neighbors the same box (height, padding, a transparent border), not a tuned number. For an overlap check, use the same line boxes, because a heading's block spans its whole container.

## Comparing two builds on live data

If the data does not contain the case, both builds look the same and the comparison shows nothing. Count the rows that match the case first. If there are none, create one through the app's own API, compare, delete it, and count again.

Use a check that can be true only on the surface under test, such as a count in one region. A search for a word in the whole page can match another region.

## Fixtures

- Start each run from a fresh fixture, and print its starting counts. State from the last run can hide the path that you want to test.
- Check the error on every setup write. A failed setup gives a believable screenshot of a bug that does not exist.
- Let the script remove its own leftovers first, limited to its own name prefix.

## What a screenshot cannot prove

- **Text:** scaling loses letters. Compare with the source string before you report a typo.
- **Color:** a translucent layer photographs as neither color. Read the computed value, pseudo-elements included.
- **Geometry:** the image may show the middle of a transition. Poll the box until it stops changing.

A false finding costs someone a fix for a defect that does not exist.

## Find the region without a browser

For a server-rendered page behind a login, fetch it with a real session cookie and compare byte offsets:

```bash
grep -bo '<section\|<the row title>' page.html
```

A title whose offset lies between two section offsets is inside the first section. Two traps: `grep -c` counts lines, and minified HTML is one line. In Next.js, the data after the markup repeats every string, so use the first occurrence.

## Hover and random layouts

- Before you assert a hover effect, confirm what is under the pointer with `document.elementFromPoint(x, y)`. An element that extends off the screen can have a negative `x`.
- Check a layout that is random per load over several loads at each width.
- On a page that still animates, do not click coordinates from a screenshot. Poll for the element, then click it.

## Production settings are part of the check

Before a deploy, compare production's environment variables, database and region with the environment that you tested. A site on the wrong database looks perfect and shows old data. Treat each difference as a defect until you can explain it.
