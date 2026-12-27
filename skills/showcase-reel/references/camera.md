# Camera

All motion comes from keyframes. Write a `tour` for the usual case; write `keyframes` when the user asks for something the tour cannot do.

- Keyframes
- The default tour
- Cheat sheet
- Speed and readability
- 16:9
- Custom examples

## Keyframes

A keyframe is a moment in seconds and the camera state at that moment. Between two keyframes every value eases with ease-in-out. A field left out inherits the value of the previous keyframe.

| Field | Meaning |
|---|---|
| `t` | Time in seconds |
| `scale` | Zoom of the card: 1.0 is the card at rest size |
| `target` | `"center"` or a part name: the card point that lands on the anchor |
| `anchor` | `"wide"` (the rest position) or `"focus"` (the close-up position); defaults from `target` |
| `tilt` | Degrees, applied as rotateX(+tilt) rotateY(-tilt) on the card. 0 to 7 |
| `blur` | Pixels of blur on the parts that are not in focus |
| `focus` | The part that stays sharp; defaults to `target` when it is a part |
| `caption` | Text shown from this keyframe until the next keyframe that has a caption |

To hold a shot, repeat the same state at a later `t`. To move, change the state. The last keyframe sets the duration.

## The default tour

`tour` turns four lines into keyframes:

```json
"tour": {
  "order": ["catat", "bagi"],
  "captions": ["Satu aplikasi untuk catatan dan tugas tim.", "Catat dalam 5 detik.", "12.480 catatan minggu ini.", "Semua pekerjaan tim, di satu tempat."]
}
```

| Time | What happens |
|---|---|
| 0 | Whole screen at 0.86, opening caption |
| 1.0 | Whole screen at 1.0 |
| 2.0 | Start of the glide to the first part |
| 2.9 | First part at `focus_scale`, tilt and blur on, its caption |
| 4.0 | Start of the glide to the next part |
| … | 2 seconds per part |
| last part + 1.1 s | Closing caption, pull-back starts |
| + 1.4 s | Whole screen at 0.86 again |

Duration: 3.4 s plus 2 s per part. With one part the hold on it is longer.

## Cheat sheet

| Setting | Options | Where |
|---|---|---|
| **Zoom at rest** | far 0.8, normal 0.86 (default), close 1.0 | `tour.wide_scale` |
| **Zoom on a part** | medium 1.6, close 2.2 (default), detail 3.0 | `tour.focus_scale` |
| **Tilt** | flat 0, default 7, strong 14 | `tour.tilt` |
| **Soft focus** | off 0, soft 4 (default), strong 8 | `tour.blur` |
| **Order** | any list of parts; the first is visited first | `tour.order` |
| **Speed** | default; ×0.75 is brisk; ×1.3 is calm | `duration` |
| **Opening** | whole screen (default); or straight into the first part | keyframes |
| **Closing** | back to the whole screen (default); or stay on the last part | keyframes |
| **Edge of the sharp region** | 70 px outside the part (default); smaller follows the part tightly | `grow` |

Tilt above 7 was tried: UI text starts to lean. Keep 7 unless the user asks for more.

## Speed and readability

A 40 px caption of eight words needs about 1.2 s to read. The default tour gives each caption 1.1 to 2 s. To go faster, shorten captions first, then `duration`. A glide shorter than 0.6 s feels like a cut.

## 16:9

Same plan; set `"ratio": "16:9"`. The card is 1280 px wide at x 600, the title is a narrow column at the left, and the close-up lands on (1270, 540). A wide section fits better here than in 9:16.

## Custom examples

Straight into the first part, no opening wide shot, tilt 0:

```json
"keyframes": [
  {"t": 0, "scale": 2.2, "target": "catat", "tilt": 0, "blur": 4, "caption": "Catat dalam 5 detik."},
  {"t": 2.5, "scale": 2.2, "target": "catat", "tilt": 0, "blur": 4},
  {"t": 3.5, "scale": 0.86, "target": "center", "tilt": 0, "blur": 0, "caption": "Semua pekerjaan tim, di satu tempat."}
]
```

One part only, then stay on it (no pull-back):

```json
"keyframes": [
  {"t": 0, "scale": 0.86, "target": "center", "caption": "Satu angka yang penting hari ini."},
  {"t": 1.2, "scale": 1.0, "target": "center"},
  {"t": 2.4, "scale": 2.6, "target": "bagi", "tilt": 7, "blur": 6, "caption": "12.480 catatan minggu ini."},
  {"t": 6.0, "scale": 2.8, "target": "bagi", "tilt": 7, "blur": 6}
]
```

Three parts, faster, no soft focus:

```json
"tour": {"order": ["catat", "bagi", "pantau"], "blur": 0, "tilt": 4,
         "captions": ["Tiga hal yang berubah.", "Catat dalam 5 detik.", "Bagi ke tim.", "Pantau lewat ponsel.", "Satu tempat."]},
"duration": 7.5
```
