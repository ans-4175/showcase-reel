#!/usr/bin/env python3
"""Render stills and a clip from a stage page built by build_stage.py, through anoa.

usage: render_stage.py STAGE.html [--out DIR] [--stills 1.0,3.2,...] [--clip NAME]
                                  [--fps N] [--duration S] [--port N] [--draft] [--keep] [--web]

Every frame is produced by calling the page's __frame(t), so two renders are identical.
--draft renders the same frames and downscales to half size in the encode.
--web also writes NAME-web/: two sizes, a poster, and an embed snippet for a web page.
"""
import argparse
import functools
import http.server
import shutil
import subprocess
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sr_anoa

RATIOS = {"r9": (1080, 1920), "r16": (1920, 1080)}


def serve(directory):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(Quiet, directory=str(directory))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}/stage.html"


def ffmpeg(frames_dir, out, fps, draft):
    vf = ["-vf", "scale=iw/2:-2"] if draft else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(frames_dir / "%05d.png"),
                    *vf, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(out)], check=True)


def web_preset(clip):
    """NAME-web/: the clip at full width and half width, a poster from the first frame, an embed snippet."""
    clip = Path(clip)
    web = clip.parent / (clip.stem + "-web")
    web.mkdir(exist_ok=True)
    width = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width",
                                "-of", "csv=p=0", str(clip)], capture_output=True, text=True).stdout.strip())
    for w in (width, width // 2):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(clip), "-vf", f"scale={w}:-2", "-c:v", "libx264",
                        "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        str(web / f"{clip.stem}-{w}.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(clip), "-frames:v", "1", "-q:v", "3",
                    str(web / "poster.jpg")], check=True)
    ratio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height", "-of", "csv=p=0", str(clip)], capture_output=True, text=True).stdout.strip().split(",")
    template = (Path(__file__).resolve().parent.parent / "assets" / "embed.html").read_text()
    (web / "embed.html").write_text(template.replace("__STEM__", clip.stem).replace("9/16", f"{ratio[0]}/{ratio[1]}"))
    return web


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage")
    ap.add_argument("--out")
    ap.add_argument("--stills", help="comma-separated times in seconds")
    ap.add_argument("--clip", help="output mp4 name (inside --out)")
    ap.add_argument("--fps", type=int)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--port", type=int, default=sr_anoa.DEFAULT_PORT)
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--keep", action="store_true", help="leave anoa running")
    ap.add_argument("--web", action="store_true", help="also write the web preset next to the clip")
    a = ap.parse_args()
    stage = Path(a.stage).resolve()
    if not stage.exists():
        raise SystemExit(f"stage not found: {a.stage}")
    html = stage.read_text()
    size = next((RATIOS[k] for k in RATIOS if f'id="stage" class="{k}"' in html), None)
    if not size:
        raise SystemExit("stage.html has no #stage with class r9 or r16")
    out = Path(a.out).resolve() if a.out else stage.parent
    out.mkdir(parents=True, exist_ok=True)
    stills = [float(x) for x in a.stills.split(",")] if a.stills else []

    httpd, url = serve(stage.parent)
    pid, started = sr_anoa.start(a.port)
    try:
        rc, _, err = sr_anoa.run(a.port, "tab", "new", "--name", "reel", url)
        if rc != 0:
            raise SystemExit(f"cannot open stage: {err}")
        tab = "reel"
        sr_anoa.run(a.port, "set", "viewport", str(size[0]), str(size[1]), "1", tab=tab)
        sr_anoa.run(a.port, "wait", "--ms", "1200", tab=tab)
        fps = a.fps or int(sr_anoa.eval_js(a.port, "String(PLAN.fps)", tab))
        duration = a.duration or float(sr_anoa.eval_js(a.port, "String(__duration)", tab))

        def grab(t, path):
            sr_anoa.eval_js(a.port, f"__frame({t})", tab=tab)
            sr_anoa.run(a.port, "wait", "--ms", "60", tab=tab)
            sr_anoa.screenshot(a.port, path, tab=tab)

        if stills:
            (out / "stills").mkdir(exist_ok=True)
            for t in stills:
                grab(t, out / "stills" / f"t{t:05.2f}.png")
                print(f"still  t={t:g}s → {(out / 'stills' / f't{t:05.2f}.png').name}")
        if a.clip:
            frames = out / "frames"
            shutil.rmtree(frames, ignore_errors=True)
            frames.mkdir()
            n = int(round(duration * fps))
            for i in range(n):
                grab(i / fps, frames / f"{i:05d}.png")
            target = out / (a.clip if a.clip.endswith(".mp4") else a.clip + ".mp4")
            ffmpeg(frames, target, fps, a.draft)
            shutil.rmtree(frames)
            print(f"clip   {n} frames, {duration:g}s @ {fps}fps → {target}")
            if a.web:
                print(f"web    → {web_preset(target)}")
    finally:
        httpd.shutdown()
        if not a.keep:
            sr_anoa.stop(a.port, pid, started)


if __name__ == "__main__":
    main()
