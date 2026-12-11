"""Generate (or reuse) the narration audio for every line, in parallel.

Run:  ../.venv/bin/python pregen_audio.py [chapter ...]
Prints each line's duration and the total per chapter.
"""
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

from manimgx.audio.sound import cached

from narration import N
from voice_select import VOICE

FOLDER = pathlib.Path(__file__).parent / "voice"


def one(text: str) -> float:
    return cached(VOICE, text, FOLDER).duration


def main() -> None:
    chapters = [int(a) for a in sys.argv[1:]] or sorted(N)
    jobs = [(c, k, t) for c in chapters for k, t in enumerate(N[c])]
    with ThreadPoolExecutor(6) as ex:
        durs = list(ex.map(lambda j: one(j[2]), jobs))
    total = 0.0
    for c in chapters:
        d = [x for (cc, _, _), x in zip(jobs, durs) if cc == c]
        words = sum(len(t.split()) for t in N[c])
        print(f"ch{c:02d}: {len(d)} lines, {sum(d):6.1f} s, {words} words, "
              f"{words / sum(d) * 60:.0f} wpm")
        total += sum(d)
    print(f"total speech: {total:.1f} s = {total / 60:.2f} min")


if __name__ == "__main__":
    main()
