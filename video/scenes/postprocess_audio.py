"""Tighten the cached narration: trim leading/trailing silence and speed speech up by
TEMPO with a pitch-preserving filter (ffmpeg atempo). Originals are kept in
audio/narration_raw. Idempotent: a manifest records processed files.

Run:  ../.venv/bin/python postprocess_audio.py
"""
import json
import os
import pathlib
import shutil
import subprocess

from manimgx._engine import digest

TEMPO = float(os.environ.get("SS_TEMPO", "1.0"))  # George ~157 wpm: 1.0; Gemini Sulafat ~147 wpm: 1.12 (round 11)
ONLY = os.environ.get("SS_ONLY_VOICE", "")  # process only files whose voice repr contains this
FOLDER = pathlib.Path(__file__).resolve().parent.parent / "audio" / "narration"
RAW = FOLDER.parent / "narration_raw"
MANIFEST = FOLDER.parent / "narration_processed.json"

FILTER = (
    "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,"
    "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,areverse,"
    f"atempo={TEMPO}"
)


def main() -> None:
    RAW.mkdir(exist_ok=True)
    done = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    n = 0
    for meta in sorted(FOLDER.glob("*.json")):
        rec = json.loads(meta.read_text())
        if "MyVoice" in rec.get("voice", ""):
            continue  # the narrator's own takes are processed by the recorder
        if ONLY and ONLY not in rec.get("voice", ""):
            continue
        audio = meta.with_suffix(rec["suffix"])
        data = audio.read_bytes()
        h = f"{digest(data):016x}"
        if done.get(meta.stem) == h:
            continue
        shutil.copy2(audio, RAW / audio.name)
        out = subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-i", str(audio), "-af", FILTER, "-ar", "24000",
             "-ac", "1", "-b:a", "96k", "-f", "mp3", "pipe:1"],
            capture_output=True, check=True).stdout
        audio.write_bytes(out)
        done[meta.stem] = f"{digest(out):016x}"
        n += 1
    MANIFEST.write_text(json.dumps(done, indent=1, sort_keys=True) + "\n")
    print(f"processed {n} files")


if __name__ == "__main__":
    main()
