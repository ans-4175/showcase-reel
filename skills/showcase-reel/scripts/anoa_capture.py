#!/usr/bin/env python3
"""Capture a UI screenshot through anoa and measure the element boxes a plan needs.

usage: anoa_capture.py --url URL --out DIR --size 1440x900 [--scale 2] [--name ui-desktop]
                        [--wait 4000] [--measure name=selector ...] [--hide selector ...]
                        [--full-page] [--profile NAME] [--port N]

Writes DIR/<name>.png and prints the JSON for a plan: asset plus parts, in css px of the capture.
--full-page grows the viewport to the document height (up to 6000 px) before capturing.
Use a --profile named after the repo when the page needs a login (see the anoa skill).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sr_anoa

MEASURE = """(names) => JSON.stringify(names.map(([name, sel]) => {
  const el = document.querySelector(sel); if (!el) return [name, null];
  const r = el.getBoundingClientRect();
  return [name, [Math.round(r.left + scrollX), Math.round(r.top + scrollY), Math.round(r.width), Math.round(r.height)]];
}))"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", default="1440x900")
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--name", default="ui")
    ap.add_argument("--wait", type=int, default=4000, help="ms to let the page settle before the capture")
    ap.add_argument("--measure", action="append", default=[], help="name=css-selector, repeatable")
    ap.add_argument("--hide", action="append", default=[], help="css-selector to hide, repeatable")
    ap.add_argument("--full-page", action="store_true")
    ap.add_argument("--profile")
    ap.add_argument("--port", type=int, default=sr_anoa.DEFAULT_PORT)
    a = ap.parse_args()
    w, h = map(int, a.size.lower().split("x"))
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    shot = out / f"{a.name}.png"
    measures = [m.split("=", 1) for m in a.measure]

    pid, started = sr_anoa.start(a.port, a.profile)
    try:
        tab = "cap"
        rc, _, err = sr_anoa.run(a.port, "tab", "new", "--name", tab, a.url)
        if rc != 0:
            raise SystemExit(f"cannot open {a.url}: {err}")
        sr_anoa.run(a.port, "set", "viewport", str(w), str(h), str(a.scale), tab=tab)
        sr_anoa.run(a.port, "wait", "--load", tab=tab)
        sr_anoa.eval_js(a.port, sr_anoa.HIDE_SCROLLBARS, tab=tab)
        if a.hide:
            sr_anoa.eval_js(a.port, f"{json.dumps(a.hide)}.forEach(s => document.querySelectorAll(s).forEach(e => e.style.display = 'none')); 'ok'", tab=tab)
        if a.full_page:
            height = min(6000, int(sr_anoa.eval_js(a.port, "String(document.documentElement.scrollHeight)", tab=tab)))
            sr_anoa.run(a.port, "set", "viewport", str(w), str(height), str(a.scale), tab=tab)
            h = height
        sr_anoa.eval_js(a.port, "scrollTo(0, 0); 'ok'", tab=tab)
        sr_anoa.run(a.port, "wait", "--ms", str(a.wait), tab=tab)
        sr_anoa.screenshot(a.port, shot, tab=tab)
        parts = {}
        missing = []
        if measures:
            for name, rect in json.loads(sr_anoa.eval_js(a.port, f"({MEASURE})({json.dumps(measures)})", tab=tab)):
                (parts.__setitem__(name, rect) if rect else missing.append(name))
        sr_anoa.run(a.port, "tab", "close", tab)
    finally:
        sr_anoa.stop(a.port, pid, started)
    if missing:
        raise SystemExit(f"selectors not found: {', '.join(missing)}")
    print(json.dumps({"asset": {"image": str(shot), "css_size": [w, h]}, "parts": parts}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
