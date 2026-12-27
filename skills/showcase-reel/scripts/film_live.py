#!/usr/bin/env python3
"""Film a section of a live page: real UI, real animations, the Etalase camera tour, identical frames
every run. Nothing is written into the page's project.

usage: film_live.py --url URL --section SELECTOR --parts name=selector[...] --out DIR
                     [--plan PLAN.json] [--ratio 9:16|16:9] [--title TEXT] [--tour a,b]
                     [--captions "c0|c1 per part|c_last"] [--stills 1.0,3.4] [--clip NAME]
                     [--fps N] [--duration S] [--animation seek|native] [--settle-ms 1200]
                     [--hide selector ...] [--profile NAME] [--port N] [--draft] [--web]

--animation seek (default) pins CSS animations to the page clock, so entrance animations play in the
same place on every render. Use native when the page starts animations on scroll or on interaction.
A PLAN.json supplies title, tokens, tour or keyframes, duration; parts and sizes come from the page.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_stage
import render_stage
import sr_anoa

RATIOS = {"9:16": (1080, 1920), "16:9": (1920, 1080)}


def with_playwright():
    """Run with an interpreter that has Playwright: this one, or any pyenv python that imports it."""
    try:
        import playwright  # noqa: F401
        return
    except ImportError:
        pass
    import glob
    import os
    for py in sorted(glob.glob(os.path.expanduser("~/.pyenv/versions/*/bin/python")), reverse=True):
        if subprocess.run([py, "-c", "import playwright"], capture_output=True).returncode == 0:
            os.execv(py, [py, str(Path(__file__).resolve()), *sys.argv[1:]])
    raise SystemExit("Playwright for Python is required (pip install playwright)")


def live_plan(a, info, tokens):
    """Build the plan from the page's own sizes, with the same rules as build_stage.resolve."""
    plan = json.loads(Path(a.plan).read_text()) if a.plan else {}
    plan.setdefault("ratio", a.ratio)
    plan.setdefault("title", a.title or "")
    plan.setdefault("tokens", tokens)
    if a.tour:
        plan["tour"] = {"order": [p for p in a.tour.split(",") if p],
                        "captions": [c.strip() for c in (a.captions or "").split("|")]}
    if plan.get("tour"):
        plan.pop("keyframes", None)
    plan["asset"] = {"image": "live", "css_size": info["css_size"]}
    plan["parts"] = info["parts"]
    return build_stage.resolve(plan)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--section", required=True, help="css selector of the section to film")
    ap.add_argument("--parts", action="append", default=[], help="name=css-selector inside the section, repeatable")
    ap.add_argument("--out", required=True)
    ap.add_argument("--plan")
    ap.add_argument("--ratio", default="9:16", choices=list(RATIOS))
    ap.add_argument("--title")
    ap.add_argument("--tour", help="part order, e.g. catat,bagi")
    ap.add_argument("--captions", help='"opening|one per part|closing"')
    ap.add_argument("--stills")
    ap.add_argument("--clip")
    ap.add_argument("--fps", type=int)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--animation", default="seek", choices=["seek", "native"])
    ap.add_argument("--animation-offset-ms", type=int, default=0,
                    help="film time 0 equals this point of the page's CSS animations (0: they restart at the opening)")
    ap.add_argument("--settle-ms", type=int, default=1200)
    ap.add_argument("--hide", action="append", default=[])
    ap.add_argument("--profile")
    ap.add_argument("--port", type=int, default=sr_anoa.DEFAULT_PORT)
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--web", action="store_true")
    a = ap.parse_args()
    with_playwright()
    from playwright.sync_api import sync_playwright

    parts = dict(p.split("=", 1) for p in a.parts)
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    size = RATIOS[a.ratio]
    assets = HERE.parent / "assets"
    pid, started = sr_anoa.start(a.port, a.profile)
    try:
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(f"http://127.0.0.1:{a.port}")
            page = browser.contexts[0].new_page()
            page.set_viewport_size({"width": size[0], "height": size[1]})
            page.clock.install(time=0)
            try:
                page.clock.pause_at(0.2)
            except Exception:
                page.clock.pause_at(1.0)
            page.goto(a.url, wait_until="load")
            page.clock.run_for(a.settle_ms)
            clock = {"ms": page.evaluate("() => performance.now()")}   # film time t = 0
            clock["now"] = clock["ms"]
            if a.hide:
                page.evaluate("sels => sels.forEach(s => document.querySelectorAll(s).forEach(e => e.style.display = 'none'))", a.hide)
            for name in ("camera.js", "live.js"):
                page.evaluate("() => {" + (assets / name).read_text() + "}")
            file_plan = json.loads(Path(a.plan).read_text()) if a.plan else {}
            opts = {"section": a.section, "parts": parts, "ratio": a.ratio, "title": a.title or "",
                    "tokens": {**build_stage.TOKEN_DEFAULTS, **file_plan.get("tokens", {})}}
            info = page.evaluate("o => ShowcaseReelLive.prepare(o)", opts)
            if info["missing"]:
                raise SystemExit(f"parts not found inside the section: {', '.join(info['missing'])}")
            plan = live_plan(a, info, opts["tokens"])
            mounted = page.evaluate("([o, plan]) => ShowcaseReelLive.start(o, plan)", [opts, plan])
            fps, duration = a.fps or plan["fps"], a.duration or plan["duration"]
            (out / "plan.resolved.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
            print(f"section css {info['css_size']} -> card {mounted['card']}, {duration:g}s @ {fps}fps, parts {list(info['parts'])}")

            def advance(t):
                """Move the page clock to film time t; JS timers and counters follow."""
                target = clock["ms"] + t * 1000
                ticks = int(round(target)) - int(round(clock["now"]))
                if ticks > 0:
                    page.clock.run_for(ticks)
                    clock["now"] = int(round(clock["now"])) + ticks

            def frame(t, path):
                advance(t)
                page.evaluate("t => window.__sr.frame(t)", t)
                if a.animation == "seek":
                    page.evaluate("ms => ShowcaseReelLive.seek(ms)", a.animation_offset_ms + t * 1000)
                page.screenshot(path=str(path))

            if a.stills:
                (out / "stills").mkdir(exist_ok=True)
                for t in [float(x) for x in a.stills.split(",")]:
                    path = out / "stills" / f"t{t:05.2f}.png"
                    frame(t, path)
                    print(f"still  t={t:g}s → {path.name}")
            if a.clip:
                frames = out / "frames"
                frames.mkdir(exist_ok=True)
                n = int(round(duration * fps))
                for i in range(n):
                    frame(i / fps, frames / f"{i:05d}.png")
                target = out / (a.clip if a.clip.endswith(".mp4") else a.clip + ".mp4")
                render_stage.ffmpeg(frames, target, fps, a.draft)
                for f in frames.glob("*.png"):
                    f.unlink()
                frames.rmdir()
                print(f"clip   {n} frames, {duration:g}s @ {fps}fps → {target}")
                if a.web:
                    print(f"web    → {render_stage.web_preset(target)}")
            page.close()
            browser.close()
    finally:
        sr_anoa.stop(a.port, pid, started)


if __name__ == "__main__":
    main()
