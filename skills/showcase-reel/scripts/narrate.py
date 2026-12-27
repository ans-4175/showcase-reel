#!/usr/bin/env python3
"""Make a narration track, one clip per caption, and stretch the tour so every line fits.

usage: narrate.py PLAN.json --out DIR [--voice NAME] [--rate WPM] [--lead 0.25] [--tail 0.45]
                           [--write-plan] [--force]

Each caption becomes DIR/line-NN.wav. The slot a caption occupies in the film is lengthened to
lead + narration + tail when the line is longer than the slot. With --write-plan the new slot
lengths go back into the plan (tour.durations), so the next build and render follow the narration.
The default voice is the macOS `say` voice for Indonesian; --voice picks another one (`say -v '?'`).
Any TTS works: write line-01.wav, line-02.wav, ... into DIR yourself and run without --force.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_stage


def audio_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def speak(text, wav, voice, rate):
    aiff = wav.with_suffix(".aiff")
    subprocess.run(["say", "-v", voice, "-r", str(rate), "-o", str(aiff), text], check=True)
    # `say` can add a long pause before a line, especially one with numbers: trim both ends so the timing is the speech
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(aiff), "-ar", "48000", "-ac", "1",
                    "-af", "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=1:stop_threshold=-45dB:stop_duration=0.12",
                    str(wav)], check=True)
    aiff.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice", default="Damayanti")
    ap.add_argument("--rate", type=int, default=170)
    ap.add_argument("--lead", type=float, default=0.25, help="seconds before the line starts in its slot")
    ap.add_argument("--tail", type=float, default=0.45, help="seconds kept after the line ends")
    ap.add_argument("--write-plan", action="store_true", help="write the new slot lengths into the plan file")
    ap.add_argument("--force", action="store_true", help="re-speak lines that already exist")
    a = ap.parse_args()
    plan_path = Path(a.plan).resolve()
    raw = json.loads(plan_path.read_text())
    plan = build_stage.resolve({**raw, "asset": raw.get("asset") or {"image": "narration", "css_size": [1, 1]}})
    cues = sorted((k for k in plan["keyframes"] if k.get("caption")), key=lambda k: k["t"])
    if not cues:
        raise SystemExit("the plan has no captions")
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    lines = []
    for i, cue in enumerate(cues):
        wav = out / f"line-{i + 1:02d}.wav"
        if a.force or not wav.exists():
            speak(cue["caption"], wav, a.voice, a.rate)
        duration = audio_duration(wav)
        end = cues[i + 1]["t"] if i + 1 < len(cues) else plan["duration"]
        lines.append({"line": i + 1, "text": cue["caption"], "file": wav.name, "start": cue["t"], "slot": round(end - cue["t"], 3),
                      "duration": round(duration, 3), "needed": round(a.lead + duration + a.tail, 3)})
    (out / "timings.json").write_text(json.dumps({"plan": str(plan_path), "lines": lines}, indent=1, ensure_ascii=False))

    too_long = [l for l in lines if l["needed"] > l["slot"] + 0.01]
    for l in lines:
        flag = "  longer than its slot" if l in too_long else ""
        print(f"{l['line']:02d}  {l['start']:5.2f}s  slot {l['slot']:4.2f}s  speech {l['duration']:4.2f}s  needs {l['needed']:4.2f}s{flag}")
    if not too_long:
        print("every line fits; the plan stays as it is")
        return
    if not raw.get("tour"):
        raise SystemExit("a plan with explicit keyframes is not adjusted automatically; lengthen the slots by hand")
    slots = [max(l["slot"], l["needed"]) for l in lines]
    raw["tour"]["durations"] = {"opening": round(slots[0], 2), "parts": [round(x, 2) for x in slots[1:-1]], "closing": round(slots[-1], 2)}
    target = plan_path if a.write_plan else plan_path.with_name(plan_path.stem + ".narrated.json")
    target.write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n")
    print(f"slot lengths written to {target}")


if __name__ == "__main__":
    main()
