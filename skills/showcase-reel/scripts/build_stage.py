#!/usr/bin/env python3
"""Build a self-contained stage page from a plan.

usage: build_stage.py PLAN.json [--out DIR]

The plan says what to film and how the camera moves. Either write `keyframes` yourself or describe a
`tour` and the default keyframes are generated. The output stage.html exposes `__frame(t)`.

Plan fields (all optional unless marked):
  ratio        "9:16" (default) or "16:9"
  duration     seconds (default 3.0)
  fps          default 30
  title        headline; "\\n" starts a new line
  tokens       canvas, ink, muted, font, title_size, caption_size, studio_light, radius
  asset        required: {"image": PATH, "css_size": [w, h]}  (css_size = page size the image was captured at)
  card         [w, h] on the stage; default fits the showcase zone
  parts        required for a tour: {"name": [x, y, w, h]} in css px of the asset
  tour         {"order": [part, ...], "captions": [c0, c1 per part, c_last], "tilt": 7, "blur": 4,
                "focus_scale": 2.2, "wide_scale": 0.86}
  keyframes    explicit list; see references/camera.md
  anchor       {"wide": [x, y], "focus": [x, y]} stage points; default per ratio
  grow         padding around the sharp region, stage px (default 70)
"""
import html
import json
import shutil
import sys
from pathlib import Path

RATIOS = {"9:16": (1080, 1920), "16:9": (1920, 1080)}
TOKEN_DEFAULTS = {
    "canvas": "#0B0C0F", "ink": "#F4F5F7", "muted": "rgba(244,245,247,.66)",
    "font": '"Avenir Next", -apple-system, "Helvetica Neue", Helvetica, Arial, sans-serif',
    "title_size": 80, "caption_size": 40, "studio_light": "rgba(255,255,255,.075)", "radius": "28px",
}


def fit_card(ratio, css_w, css_h):
    """Card size on the stage: full width of the showcase zone, or shrunk to fit its height."""
    if ratio == "9:16":
        scale = min(936 / css_w, 840 / css_h)
    else:
        scale = min(1280 / css_w, 980 / css_h)
    return [round(css_w * scale), round(css_h * scale)]


def anchors(ratio, card):
    """Stage points where the card centre lands: whole view, and zoomed on a part."""
    if ratio == "9:16":
        return {"wide": [540, 640 + card[1] / 2], "focus": [540, 1060]}
    return {"wide": [600 + card[0] / 2, 540], "focus": [1270, 540]}


def tour_keyframes(tour, duration=None):
    """Default tour: whole view 2 s, 2 s per part (glide 0.9 s, then hold), pull back 1.4 s.
    One caption for each of those moments. 3.4 s + 2 s per part; `duration` scales it."""
    order, caps = tour["order"], tour["captions"]
    fs, ws, tilt, blur = tour.get("focus_scale", 2.2), tour.get("wide_scale", 0.86), tour.get("tilt", 7), tour.get("blur", 4)
    if len(caps) != len(order) + 2:
        raise SystemExit(f"tour.captions needs {len(order) + 2} lines (opening, one per part, closing); got {len(caps)}")
    zoomed = {"scale": fs, "tilt": tilt, "blur": blur}
    kf = [{"t": 0, "scale": ws, "target": "center", "caption": caps[0]},
          {"t": 1.0, "scale": 1.0, "target": "center"},
          {"t": 2.0, "scale": 1.0, "target": "center"}]
    for i, part in enumerate(order):
        kf.append({"t": round(2.9 + 2 * i, 3), "target": part, "caption": caps[i + 1], **zoomed})
        kf.append({"t": round(4.0 + 2 * i, 3), "target": part, **zoomed})
    kf[-1]["caption"] = caps[-1]
    kf.append({"t": round(2 * len(order) + 3.4, 3), "scale": ws, "target": "center", "tilt": 0, "blur": 0})
    if duration:
        scale = duration / kf[-1]["t"]
        for k in kf:
            k["t"] = round(k["t"] * scale, 3)
    return kf


def resolve(plan):
    out = dict(plan)
    out["ratio"] = ratio = out.get("ratio", "9:16")
    if ratio not in RATIOS:
        raise SystemExit(f"ratio must be one of {list(RATIOS)}")
    asset = out.get("asset") or {}
    if "image" not in asset or "css_size" not in asset:
        raise SystemExit("asset.image and asset.css_size are required")
    out["duration"] = float(out.get("duration", 3.0))
    out["fps"] = int(out.get("fps", 30))
    out.setdefault("title", "")
    out["tokens"] = {**TOKEN_DEFAULTS, **out.get("tokens", {})}
    out.setdefault("parts", {})
    for name, r in out["parts"].items():
        if len(r) != 4:
            raise SystemExit(f"part {name}: expected [x, y, w, h]")
        if r[0] + r[2] > asset["css_size"][0] + 1 or r[1] + r[3] > asset["css_size"][1] + 1:
            raise SystemExit(f"part {name} lies outside the asset ({asset['css_size']})")
    out["card"] = out.get("card") or fit_card(ratio, *asset["css_size"])
    out["anchor"] = out.get("anchor") or anchors(ratio, out["card"])
    if "keyframes" not in out:
        if "tour" not in out:
            raise SystemExit("give either keyframes or tour")
        given = plan.get("duration")
        out["keyframes"] = tour_keyframes(out["tour"], given)
    out["duration"] = float(out["keyframes"][-1]["t"])
    return out


def build(plan, out_dir: Path):
    here = Path(__file__).resolve().parent.parent
    plan = resolve(plan)
    out_dir.mkdir(parents=True, exist_ok=True)
    image = Path(plan["asset"]["image"])
    if not image.is_absolute():
        image = (plan.get("_plan_dir", Path.cwd()) / image).resolve()
    if not image.exists():
        raise SystemExit(f"asset image not found: {image}")
    target = out_dir / ("asset" + image.suffix.lower())
    if image.resolve() != target.resolve():
        shutil.copyfile(image, target)
    t = plan["tokens"]
    tokens_css = (f":root{{--canvas:{t['canvas']};--ink:{t['ink']};--muted:{t['muted']};--font:{t['font']};"
                  f"--title-size:{t['title_size']}px;--caption-size:{t['caption_size']}px;"
                  f"--studio-light:{t['studio_light']};--radius:{t['radius']};}}")
    caps = [k["caption"] for k in sorted(plan["keyframes"], key=lambda k: k["t"]) if k.get("caption")]
    stage = (here / "assets" / "stage.html").read_text()
    public = {k: v for k, v in plan.items() if not k.startswith("_") and k != "tour"}
    for key, val in {
        "__LANG__": plan.get("lang", "id"), "__TITLE__": html.escape(plan["title"].replace("\n", " ")),
        "__TOKENS_CSS__": tokens_css, "__RATIO_CLASS__": "r9" if plan["ratio"] == "9:16" else "r16",
        "__IMAGE__": target.name, "__TITLE_HTML__": html.escape(plan["title"]),
        "__CAPS_HTML__": "".join(f'<p class="cap">{html.escape(c)}</p>' for c in caps),
        "__CAMERA_JS__": (here / "assets" / "camera.js").read_text().rstrip(),
        "__PLAN__": json.dumps(public, ensure_ascii=False),
    }.items():
        stage = stage.replace(key, val)
    (out_dir / "stage.html").write_text(stage)
    (out_dir / "plan.resolved.json").write_text(json.dumps(public, indent=1, ensure_ascii=False))
    return out_dir / "stage.html"


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        raise SystemExit(0)
    plan_path = Path(args[0]).resolve()
    out_dir = Path(args[args.index("--out") + 1]).resolve() if "--out" in args else plan_path.parent / "out"
    data = json.loads(plan_path.read_text())
    data["_plan_dir"] = plan_path.parent
    print(build(data, out_dir))
