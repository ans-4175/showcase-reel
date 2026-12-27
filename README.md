# showcase-reel

An agent skill that turns a product screen into a short showcase reel. 9:16 for Reels, TikTok and Shorts, or 16:9 for X and YouTube. The camera starts on the whole screen, moves in on each part with depth of field, then pulls back. A title and captions follow the camera. The output is an MP4.

- **The real screen, not a rebuild.** A live page is filmed through [anoa](https://github.com/porcupine-md/anoa-browser) with its animations, or a screenshot is used as it is.
- **Repeatable.** Every motion is a function of time, captured frame by frame, then encoded with ffmpeg. Two renders are identical.
- **Adds nothing to your project.** Live mode puts the stage in the browser at run time and leaves when the browser closes.
- **Manual invocation.** The skill is heavy and slow, so it runs only when you ask for it.

## Requirements

`anoa`, `ffmpeg`, `python3`. Live pages also need Playwright for Python. Check with `anoa --version` and `ffmpeg -version`.

## Install

```bash
git clone https://github.com/ans-4175/showcase-reel
cd showcase-reel && ./install.sh
```

`install.sh` links the skill into `~/.agents/skills/showcase-reel` and `~/.claude/skills/showcase-reel`. Any agent that reads those folders can use it. `./install.sh --uninstall` removes the links.

## Use

Ask your agent, in the project folder:

> Use the showcase-reel skill to make a showcase video of the pricing section at http://localhost:5173, two parts: plans and FAQ. For Reels.

The skill asks for what is missing, captures the screen, writes the plan, shows three preview stills, and renders after you agree.

By hand, without an agent, three commands:

```bash
S=skills/showcase-reel/scripts
python3 $S/anoa_capture.py --url https://example.com/pricing --out shots --size 1440x900 --scale 2 \
  --name pricing --measure "plans=.plans" --measure "faq=.faq"     # capture and measure the parts
python3 $S/build_stage.py plan.json --out out                       # plan becomes a stage page
python3 $S/render_stage.py out/stage.html --stills 1,3.4,5.4        # three preview stills
python3 $S/render_stage.py out/stage.html --clip pricing --web      # the video and a web preset
```

A live page, in one command:

```bash
python3 $S/film_live.py --url http://localhost:5173/ --section ".pricing" \
  --parts "plans=.plans" --parts "faq=.faq" --tour plans,faq \
  --captions "Clear pricing.|Three plans.|Common questions.|Try it 14 days." \
  --title "Pricing that is easy to choose." --out out/pricing --clip pricing
```

## Example

`examples/plan.json` is a complete plan for the demo page in `examples/demo/app.html`:

```bash
python3 -m http.server 8770 -d examples/demo
python3 $S/anoa_capture.py --url 'http://127.0.0.1:8770/app.html#ui' --out examples/shots --size 1440x900 --scale 2 \
  --name ui-desktop --wait 4000 --measure 'catat=.card[data-part="1"]' --measure 'bagi=.card[data-part="2"]'
python3 $S/build_stage.py examples/plan.json --out examples/out
python3 $S/render_stage.py examples/out/stage.html --clip demo
```

## Layout

```
skills/showcase-reel/
  SKILL.md              the workflow: brief, capture, plan, preview, adjust, render, check
  references/           the default design, the camera, sources, outputs, example requests
  scripts/              anoa_capture.py, film_live.py, build_stage.py, render_stage.py, narrate.py, add_audio.py
  assets/               camera.js, live.js, stage.html, embed.html
examples/               an example plan and a demo page
```

## The default design

It is called Etalase, the shop window: a dark stage, the screen as one lit object with a shadow, a camera that walks from the whole screen to each part, a soft focus outside the part in view, a tilt of 7 degrees only while the camera is close, and text inside the platform's safe zone. The details, and five other looks that were tried and rejected, are in `skills/showcase-reel/references/design.md`.

## Sound

The captions are the script. `scripts/narrate.py` speaks each caption (the macOS voice by default), measures it, and lengthens the shot slots so every line fits; build and render again, then `scripts/add_audio.py` puts the narration, and optional music ducked under the voice, onto the clip. A track made elsewhere can be added directly: `ffmpeg -i name.mp4 -i voice.m4a -c:v copy -c:a aac -shortest out.mp4`.

## Status

Tested on the bundled demo page in both modes: the image mode (anoa capture at scale 2, stage, stills, a clip at 30 fps, the web preset) and the live mode (a fake clock over the anoa CDP connection, entrance animations, a clip). Not yet tested on production sites. No 4K and no 60 fps output.

## License and attribution

MIT. See `LICENSE`. The skill was built by studying several open-source projects; the list and what each contributed is in `NOTICE.md`. The main reference is [firmanjp/ui-video-showcase](https://github.com/firmanjp/ui-video-showcase).
