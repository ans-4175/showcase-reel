# Etalase, the default look

Etalase is the shop window: a dark stage, the product screen as one lit object, and a camera that walks up to it. It was chosen on 26 Dec 2026 after five other looks were tried and rejected. Follow it by default; override tokens from the product when it has its own colors and font.

- Stage and type: the numbers that do not change
- Color tokens
- Safe zones
- The card
- Motion
- What was rejected, and why

## Stage and type

| | 9:16 (1080×1920) | 16:9 (1920×1080) |
|---|---|---|
| Title | x 72, y 220, 80 px, weight 700, line-height 1.06, tracking -0.025em | x 96, y 96, 60 px |
| Captions | 26 px under the title, 40 px, weight 500, 66% of the ink color | 18 px under the title, 32 px |
| Card at rest | 936 px wide, top at y 640, centered | 1280 px wide, starts at x 600, vertically centered |
| Card while focused | its target point lands on (540, 1060) | lands on (1270, 540) |
| Text zone the card may not enter | above y 560 | left of x 580 |

Title: one sentence, the benefit in the user's words, at most three lines. `\n` in the plan starts a new line.

Captions: one per moment, at most 10 words, and never a repeat of text already visible on the screen. The caption tells the benefit or the step; the screen shows what it looks like.

Font: the product's font. Fallback is Avenir Next, then the system font.

## Color tokens

| Token | Default | Use |
|---|---|---|
| `canvas` | `#0B0C0F` | Stage background. A near-black neutral, never a colored gradient |
| `ink` | `#F4F5F7` | Title |
| `muted` | `rgba(244,245,247,.66)` | Captions |
| `studio_light` | `rgba(255,255,255,.075)` | One soft highlight behind the card; it separates the object from the stage |
| `font` | Avenir Next, system | Everything |
| `title_size`, `caption_size` | 80, 40 | 9:16; 16:9 scales them to 75% and 80% |
| `radius` | `28px` | Card corners |

Take `canvas` from the product when it is dark and neutral. Take the accent color from the product only to name parts; the stage itself uses no accent. No kicker, badge, button, glow or gradient text.

## Safe zones

Platform controls cover parts of a 9:16 player. Keep every word inside: top 220, bottom 420, right 120, left 72. The card may run through those edges; text may not.

```
┌──────────────┐ 1080×1920
│              │ 220  top of the safe zone
│ Title        │
│ Caption      │
│              │ 560  the card is clipped here
│ ┌──────────┐ │
│ │  card    │ │
│ │          │ │
│ └──────────┘ │
│              │ 1500 bottom of the safe zone
└──────────────┘
```

## The card

The screen is one object: fully visible at rest, with a 1 px light edge (14% white) and two shadows (`0 60px 120px rgba(0,0,0,.65)` and `0 16px 40px rgba(0,0,0,.5)`). While the camera is close it grows past the frame and is clipped at the text zone. Corners stay at 28 px.

## Motion

| Moment | Motion |
|---|---|
| 0 to 0.45 s | Title rises 24 px and fades in, ease-out |
| 0 to 1 s | Card grows from 0.86 to 1.0 |
| 1 to 2 s | Rest on the whole screen |
| Each part | 0.9 s glide with ease-in-out, then hold; tilt goes to 7 degrees, other parts get 4 px blur |
| Last part | Closing caption starts with the pull-back |
| Pull-back | 1.4 s back to 0.86, tilt and blur to 0 |

Captions cross-fade: out 0.2 s before the next one, in 0.3 s after their own start. The push during a hold is 1.000 to 1.035 and easy to miss; that is intended.

## What was rejected, and why

| Look | Why it was rejected |
|---|---|
| 14 degree tilt on every shot, navy gradient, floating card, bold kicker and a pill button | The tilt made UI text hard to read; the rest was decoration that came from no product |
| Flat light canvas with the same color as the UI, thin 64 px title, outlined focus box with a chip label | No contrast between stage and object, so nothing stood out; the outline read as a debug overlay |
| Dark stage with a flat card and no tour; brand-color canvas; full-bleed UI with a scrim | Layouts without a camera tour felt static and lost the showcase feeling |

The lesson: the showcase feeling comes from the camera tour and the lit object, not from the tilt. Keep the tour, keep the tilt small.
