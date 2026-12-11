"""Prepare a render with your own voice: put the latest take of every line into
ManimGX's voice cache (scenes/voice), so a re-take replaces the old one, and report
which lines still have no recording.

Run:  ../.venv/bin/python sync_recordings.py      (then set VOICE = MY_VOICE in common.py)
"""
import json
import pathlib

from manimgx.audio.sound import cached

from narration import N
from voice_mine import MY_VOICE, RECORDINGS, line_id

FOLDER = pathlib.Path(__file__).resolve().parent / "voice"


def main() -> None:
    missing, updated, ok = [], 0, 0
    for c, lines in N.items():
        for k, text in enumerate(lines):
            rec = RECORDINGS / f"{line_id(c, k, text)}.wav"
            if not rec.exists():
                missing.append((c, k, text))
                continue
            speech = cached(MY_VOICE, text, FOLDER)  # creates the cache entry if needed
            # find the cache entry for this voice and text, and refresh its audio
            for meta in FOLDER.glob("*.json"):
                r = json.loads(meta.read_text(encoding="utf-8"))
                if r.get("text") == text and "MyVoice" in r.get("voice", ""):
                    audio = meta.with_suffix(r["suffix"])
                    if audio.read_bytes() != rec.read_bytes():
                        audio.write_bytes(rec.read_bytes())  # ManimGX re-times words from it
                        updated += 1
                    else:
                        ok += 1
            del speech
    print(f"{ok} up to date, {updated} updated, {len(missing)} missing")
    for c, k, text in missing[:20]:
        print(f"  missing: chapter {c} line {k + 1}: {text[:70]}")


if __name__ == "__main__":
    main()
