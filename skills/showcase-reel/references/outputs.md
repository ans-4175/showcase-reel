# Outputs

- Presets
- Commands
- Encode settings
- The web preset
- Naming and replacing

## Presets

Tell the user which one fits where the video goes, then render that one.

| Preset | What you get | For |
|---|---|---|
| **draft** | The same film at half size, ready in the same number of frames | Looking at motion before the final render |
| **social** | `name.mp4`, 1080×1920, 30 fps | Reels, TikTok, Shorts, WhatsApp status |
| **x** | `name.mp4`, 1920×1080, 30 fps | X, YouTube, LinkedIn, a slide |
| **web** | `name-web/`: the clip at full width and half width, `poster.jpg`, `embed.html` | A landing page; plays muted, loops, pauses off screen, shows the poster when the visitor prefers reduced motion |

## Commands

```
python3 scripts/render_stage.py out/stage.html --stills 1,3.4,5.4        # preview
python3 scripts/render_stage.py out/stage.html --clip pricing --draft      # draft
python3 scripts/render_stage.py out/stage.html --clip pricing              # social
python3 scripts/render_stage.py out/stage.html --clip pricing --web        # social + web preset
```

The live page uses the same flags on `scripts/film_live.py`. For **x**, build with `"ratio": "16:9"` first; a 9:16 film is never cropped into 16:9, it is laid out again.

## Encode settings

H.264, CRF 18, `yuv420p`, `+faststart`, 30 fps. A 7.4 s reel is about 1 MB. The web preset re-encodes at CRF 21 with `-preset slow`.

60 fps doubles the frames and the render time. Use it only when the user asks.

## The web preset

`embed.html` is a complete page with one `<video>`: `autoplay muted loop playsinline`, `poster.jpg` until it starts, `preload="none"` so it loads when needed, an IntersectionObserver that pauses it off screen, and the poster alone when `prefers-reduced-motion` is set. Copy the `<style>`, the `<div class="reel">` and the `<script>` into the page, and the folder into the site's public folder.

## Naming and replacing

A new draft replaces the old draft. A finished video is never replaced without asking; if the name exists, render under a new name or ask.

Rendering time on an M1 MacBook, 1080×1920 at 30 fps: about 0.55 s per frame through the anoa CLI, so 222 frames in about 2 minutes. The live page is faster, about 0.12 s per frame.
