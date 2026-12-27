# Sources: where the picture comes from

Use the first source that is available. The real screen beats a screenshot, and a screenshot beats a rebuild.

1. **Live page** through anoa: real UI, real animations, interactive states. Default when there is a URL.
2. **Given image or capture**: a screenshot the user supplies, or one taken with `anoa_capture.py`. For pages behind a login that anoa cannot reach, or when only a still is needed.
3. **Code, design tokens, components**: only when the screen does not exist yet, or the user asks for a layout that is not live. This skill does not rebuild UI; say so and stop, or use the given-image route with a mockup.

- Live page
- Capture an image
- Measure parts
- Log in
- What can break

## Live page

```
python3 scripts/film_live.py --url http://localhost:5173/ --section ".pricing" \
  --parts "plans=.plans" --parts "faq=.faq" --tour plans,faq \
  --captions "Harga yang jelas.|Tiga paket.|Pertanyaan umum.|Coba 14 hari." --title "Harga yang mudah dipilih." \
  --out out/pricing --stills 1,3.4,5.4
```

What it does, in order: starts anoa headless, opens the page at 1080×1920 (or 1920×1080), installs a fake clock and stops it, lets the page settle for `--settle-ms`, moves the section onto the stage, finishes the section's entrance animations to measure the resting layout, then for each frame advances the clock, rewinds CSS animations to the film time and captures.

| Flag | When |
|---|---|
| `--section` | The block to film. It becomes the card. Pick a block that fits the viewport width. |
| `parts` | `name=selector` inside the section. Every part that should go soft must be named. |
| `--plan plan.json` | Title, tokens, duration, tour or keyframes from a file instead of flags |
| `--settle-ms` | Time for lazy images and data before filming. Default 1200. Lower it when the page has counters driven by JavaScript. |
| `--animation native` | The page starts animations on scroll or on click. Not frame-repeatable. |
| `--animation-offset-ms` | Film time 0 equals this point of the CSS animations. Default 0: they restart at the opening. |
| `--hide selector` | Cookie banners, chat widgets, "Sign up" nags. Repeatable. |
| `--profile name` | A login session. Name it after the repo; see the anoa skill. |

Nothing is written into the page's project. The injection lives in the browser and goes away when anoa closes.

## Capture an image

```
python3 scripts/anoa_capture.py --url https://example.com/pricing --out shots \
  --size 1440x900 --scale 2 --name pricing --wait 4000 \
  --measure "plans=.plans" --measure "faq=.faq" --hide ".cookie-banner"
```

Prints the `asset` and `parts` blocks to paste into a plan. Scale 2 or 3 keeps text sharp when the camera zooms in. The card shows the whole image, so for a tall page capture only the block that matters: set `--size` to the block's size. `--full-page` grows the viewport to the document height (up to 6000 px) when the whole page is the subject.

## Measure parts

A part box is `[x, y, w, h]` in CSS pixels of the page, from the top-left of the capture (or of the section in live mode). Both scripts measure it. To measure by hand:

```js
JSON.stringify([...document.querySelectorAll('.card')].map(e => { const r = e.getBoundingClientRect(); return [r.x + scrollX, r.y + scrollY, r.width, r.height].map(Math.round); }))
```

For a number or a word rather than its block, measure a `Range` around the text node: the sharp region then hugs the text.

## Log in

Start anoa with a profile named after the repo and log in once by hand or with the anoa skill's flow; `--profile` then reuses the session. Treat the profile like a credential.

## What can break

| Symptom | Cause | Fix |
|---|---|---|
| "section not found" | Selector does not match, or the page is still loading | Wait longer (`--settle-ms`), or check the selector with `anoa eval "document.querySelector('…')"` |
| "part lies outside the asset" | A part is measured mid-animation or sits outside the section | The scripts finish animations before measuring; make sure the part is inside the section |
| Cards stay invisible | An entrance animation waits for an IntersectionObserver that never fires once the section moved | `--animation native`, or capture an image instead |
| Text small in the card | Section wider than the viewport; it is scaled to fit | Film 16:9, or choose a narrower section |
| Counter is already finished at the opening | JavaScript timers ran during settle | Lower `--settle-ms` |
| Scrollbar or caret in the picture | The page shows them | Both scripts hide scrollbars and carets; for a given image, re-capture |
| Colors differ from the user's browser | anoa's Chromium is older than Chrome | Check the capture; fall back to a user-supplied screenshot |
