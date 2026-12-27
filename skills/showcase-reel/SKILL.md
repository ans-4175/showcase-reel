---
name: showcase-reel
description: "Turn a product screen into a short showcase reel: 9:16 by default, 16:9 on request, with a camera tour, depth of field, a title and captions, rendered frame by frame into MP4 with ffmpeg. Films the real page through anoa (live animations) or a screenshot you are given, and adds nothing to the project's files. Manual invocation only. Use for — 'bikin video showcase', 'video UI', 'etalase', 'video fitur', 'reel untuk Reels, TikTok, Shorts', 'make a showcase video', 'product video', 'UI demo video', 'record my features grid'."
license: MIT
disable-model-invocation: true
---

# Showcase reel

A reel is a 3 to 12 second film of one screen: the whole screen first, then the camera moves from part to part and comes back. Every frame is a function of time, so a render can be repeated exactly.

Needs `anoa`, `ffmpeg`, `python3`. Live pages also need Playwright for Python (`film_live.py` finds the interpreter that has it).

## Workflow

1. **Brief.** Four things: which screen (URL or image), which two or three parts matter, where it will be posted (9:16 for Reels, TikTok, Shorts; 16:9 for X, YouTube, a landing page), and the one thing the viewer should take away. Ask only for what is missing.
2. **Get the picture.** See `references/sources.md`.
   - Live page: `scripts/film_live.py` captures, measures and films in one run.
   - Image given, or captured first: `scripts/anoa_capture.py --url … --measure name=selector …` prints the asset and the part boxes for the plan.
3. **Plan.** Copy `examples/plan.json`. Fill in the title, the parts, and one caption per moment. Use `tour`; write `keyframes` only for custom motion (`references/camera.md`). The default look is Etalase (`references/design.md`); take colors and fonts from the product when it has them.
4. **Preview before any clip.** Render three stills: opening, first part, last part. Show them to the user.
   ```
   python3 scripts/build_stage.py plan.json --out out
   python3 scripts/render_stage.py out/stage.html --stills 1,3.4,5.4
   ```
5. **Adjust in words.** Each request maps to a plan change; see `references/examples.md`. Change the plan, not the scripts.
6. **Sound, when asked.** `scripts/narrate.py plan.json --out audio --write-plan` speaks each caption and lengthens the slots to fit; build and render again, then `scripts/add_audio.py clip.mp4 audio/timings.json [--music track]` puts the voice (and ducked music) onto the clip.
7. **Render.** Draft first (`--draft`), then the clip, then the preset for where it goes (`references/outputs.md`).
8. **Check before handing over.**
   - Title and captions inside the safe zone.
   - The focused part sharp, the other parts soft.
   - Every caption on screen for at least 1.2 seconds.
   - No scrollbar, caret, cursor or cookie banner in the picture.
   - First and last frame show the whole screen.

## Scripts

| File | Job |
|---|---|
| `scripts/anoa_capture.py` | Screenshot through anoa at scale 2 or 3, hides scrollbars and banners, measures part boxes, prints plan JSON |
| `scripts/film_live.py` | Live page: puts the section on the stage, drives the page clock, renders stills or a clip |
| `scripts/build_stage.py` | `plan.json` to `out/stage.html` for the image mode |
| `scripts/render_stage.py` | `stage.html` to stills, clip, web preset |
| `scripts/narrate.py` | One spoken clip per caption, and slot lengths so every line fits |
| `scripts/add_audio.py` | Narration (and music) onto a rendered clip |
| `assets/camera.js` | The camera math and the timeline; read it to change motion, not to use it |
| `assets/live.js` | Mounts a section of a live page on the stage at run time |
| `assets/stage.html`, `assets/embed.html` | Templates used by the scripts |

## Rules

- Add nothing to the user's project. Live mode injects elements at run time and leaves when the browser closes.
- Never replace a finished video without asking. A new draft replaces the old draft.
- One browser per task. The scripts start anoa on a high port and close it; do not leave anoa running.
- Tilt stays at 7 degrees and only while the camera is close. A larger tilt and colored gradients were tried and rejected; see `references/design.md`.
- 9:16 is the default. Build 16:9 only when asked; its text column is narrow.

## Known issues

- Pages that start animations on scroll or on click: pass `--animation native`. The render is then not repeatable frame for frame.
- JavaScript-driven animations (counters, charts) follow the page clock. Keep `--settle-ms` small so they have not run ahead when the film starts.
- In live mode only the parts you name go soft. Name every part that should blur.
- A section wider than the viewport is scaled down to fit the card, and its text becomes small. Prefer a section that fits 1080 px, or film 16:9.
- The stage is 1080 p. There is no 4K output.
- Narration is slower than the default slots: four Indonesian captions need about 16 s, not 8. Run `narrate.py --write-plan` before the final render so the slots follow the voice, and keep captions short.
- The card is clipped where the text zone begins, so a tall section slides in from under the title.

## References

- `references/design.md`: Etalase, the default look: tokens, type, safe zones, stage. Read when the look must follow a brand.
- `references/camera.md`: keyframes, tours, and the cheat sheet of zoom, tilt, blur and speed. Read for custom motion.
- `references/sources.md`: live page, given image, code. How to capture, measure and log in, and what can break.
- `references/outputs.md`: draft, social, x and web presets, with encode settings.
- `references/examples.md`: requests in Indonesian and English, and the plan change each one needs.
