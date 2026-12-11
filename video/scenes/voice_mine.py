"""A ManimGX voice made of the narrator's own recordings (see video/recorder/).

Each narration line has an id `cCC-lKK-<hash of the text>`; the recorder saves the
processed take as audio/recordings/<id>.wav. Because the id contains a hash of the text,
editing a line in narration.py makes its old take stop matching (it must be re-recorded),
instead of silently using a take of different words.

To use it, set `VOICE = MY_VOICE` in common.py (instead of the ElevenLabs voice).
"""
from __future__ import annotations

import dataclasses
import hashlib
import pathlib

import manimgx as m

RECORDINGS = pathlib.Path(__file__).resolve().parent.parent / "audio" / "recordings"


def text_hash(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]


def line_id(chapter: int, k: int, text: str) -> str:
    return f"c{chapter:02d}-l{k:02d}-{text_hash(text)}"


@dataclasses.dataclass(frozen=True)
class MyVoice:
    folder: str = str(RECORDINGS)
    take: str = "v1"  # bump to force ManimGX to reload every take

    def __call__(self, text: str) -> m.Speech:
        found = sorted(pathlib.Path(self.folder).glob(f"c*-l*-{text_hash(text)}.wav"))
        if not found:
            raise FileNotFoundError(f"no recording yet for: {text[:60]!r}")
        return m.Speech(str(found[0]), text=text)


MY_VOICE = MyVoice()
