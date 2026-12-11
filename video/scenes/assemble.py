"""Assemble the chapter renders into the final video.

Inputs:  ../build/final/chNN.mp4 and chNN.srt (NN = 00..11 except 09, dropped in round 10), from render_all.sh
Outputs: ../secret-santa.mp4 (1080p30 H.264 + AAC stereo, soft English subtitle track)
         ../secret-santa.srt

Run:  ../.venv/bin/python assemble.py
Proxy (review) mode: SS_PROXY=1 SS_CHAPTERS=0,1,2,3 ../.venv/bin/python assemble.py
         reads ../build/proxy/chNN.mp4, writes ../build/proxy/review.mp4 (+ .srt), 15 fps, fast encode.
"""
import os
import json
import pathlib
import re
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
PROXY = os.environ.get("SS_PROXY") == "1"
BUILD = HERE.parent / "build" / ("proxy" if PROXY else "final")
OUT = BUILD / "review.mp4" if PROXY else HERE.parent / "secret-santa.mp4"
SRT = BUILD / "review.srt" if PROXY else HERE.parent / "secret-santa.srt"
_sel = os.environ.get("SS_CHAPTERS")
CHAPTERS = [f"ch{int(k):02d}" for k in _sel.split(",")] if _sel else [f"ch{k:02d}" for k in range(12) if k != 9]  # ch09 dropped (round 10)
FPS = 15 if PROXY else 30
ENC = ["-preset", "veryfast", "-crf", "26"] if PROXY else ["-preset", "slow", "-crf", "18"]


def duration(path: pathlib.Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])


def ts(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def parse_ts(s: str) -> float:
    h, m, rest = s.split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def merge_srt(offsets: list[float]) -> str:
    out, k = [], 1
    for name, off in zip(CHAPTERS, offsets):
        text = (BUILD / f"{name}.srt").read_text(encoding="utf-8")
        for block in re.split(r"\n\s*\n", text.strip()):
            lines = block.strip().splitlines()
            if len(lines) < 3:
                continue
            a, b = [x.strip() for x in lines[1].split("-->")]
            out.append(f"{k}\n{ts(parse_ts(a) + off)} --> {ts(parse_ts(b) + off)}\n" + "\n".join(lines[2:]) + "\n")
            k += 1
    return "\n".join(out)


def main() -> None:
    files = [BUILD / f"{c}.mp4" for c in CHAPTERS]
    missing = [f.name for f in files if not f.exists()]
    if missing:
        raise SystemExit(f"missing renders: {missing}")
    durs = [duration(f) for f in files]
    offsets = [sum(durs[:i]) for i in range(len(durs))]
    SRT.write_text(merge_srt(offsets), encoding="utf-8")

    inputs = []
    for f in files:
        inputs += ["-i", str(f)]
    n = len(files)
    # per chapter: constant 30 fps video; mono narration -> stereo 48 kHz
    parts = []
    for i in range(n):
        parts.append(f"[{i}:v]fps={FPS},format=yuv420p,setsar=1[v{i}]")
        parts.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,apad=whole_dur={durs[i]:.3f}[a{i}]")
    concat = "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a0]"
    loud = "[a0]loudnorm=I=-16:TP=-1.5:LRA=11,aformat=channel_layouts=stereo,aresample=48000[a]"
    graph = ";".join(parts + [concat, loud])
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-stats", *inputs, "-i", str(SRT), "-filter_complex", graph,
           "-map", "[v]", "-map", "[a]", "-map", f"{n}:s",
           "-c:v", "libx264", *ENC, "-profile:v", "high", "-pix_fmt", "yuv420p",
           "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-c:s", "mov_text",
           "-metadata:s:s:0", "language=eng", "-metadata", "title=The Last Name in the Hat",
           "-movflags", "+faststart", str(OUT)]
    subprocess.run(cmd, check=True)
    total = duration(OUT)
    print(f"wrote {OUT.name}: {total:.1f} s ({total / 60:.2f} min); subtitles {SRT.name}")
    for c, off, d in zip(CHAPTERS, offsets, durs):
        print(f"  {c}  starts {off / 60:5.2f} min  ({d:6.1f} s)")


if __name__ == "__main__":
    main()
