#!/usr/bin/env python3
"""Add the narration (and optional music) to a rendered clip.

usage: add_audio.py CLIP.mp4 TIMINGS.json [--music TRACK] [--music-db -15] [--out OUT.mp4]

Reads the caption times from the timings file written by narrate.py, places each line at its time
plus a short lead, ducks the music under the voice, normalizes loudness for mobile playback, and
copies the video stream untouched. Output defaults to NAME-vo.mp4 next to the clip.
"""
import argparse
import json
import subprocess
from pathlib import Path

LEAD = 0.25


def probe_duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                capture_output=True, text=True).stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("timings")
    ap.add_argument("--music", help="a track to loop under the whole clip")
    ap.add_argument("--music-db", default="-15", help="music level before ducking, in dB")
    ap.add_argument("--out")
    a = ap.parse_args()
    clip = Path(a.clip).resolve()
    timings = json.loads(Path(a.timings).read_text())
    audio_dir = Path(a.timings).resolve().parent
    lines = timings["lines"]
    if not lines:
        raise SystemExit("no lines in the timings file")
    duration = probe_duration(clip)
    out = Path(a.out) if a.out else clip.with_name(clip.stem + "-vo.mp4")

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(clip)]
    filters, labels = [], []
    for k, line in enumerate(lines, start=1):
        cmd += ["-i", str(audio_dir / line["file"])]
        ms = int(round((line["start"] + LEAD) * 1000))
        filters.append(f"[{k}:a]aresample=48000,adelay=delays={ms}:all=1[n{k}]")
        labels.append(f"[n{k}]")
    filters.append("".join(labels) + ("amix=inputs=%d:normalize=0" % len(labels)) + "[nar]")
    if a.music:
        music_index = len(lines) + 1
        cmd += ["-stream_loop", "-1", "-i", a.music]
        filters.append(f"[{music_index}:a]aresample=48000,volume={a.music_db}dB[mus]")
        filters.append("[nar]asplit=2[nar1][nar2]")   # a filter output may be used once; the voice is the sidechain and the mix
        filters.append("[mus][nar1]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=400:makeup=1[duck]")
        filters.append("[duck][nar2]amix=inputs=2:normalize=0[mix]")
        filters.append("[mix]apad,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    else:
        filters.append("[nar]apad,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    cmd += ["-filter_complex", ";".join(filters), "-map", "0:v:0", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{duration:.3f}", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print(f"{out}  {duration:.2f}s, {len(lines)} lines" + (", with music" if a.music else ""))


if __name__ == "__main__":
    main()
