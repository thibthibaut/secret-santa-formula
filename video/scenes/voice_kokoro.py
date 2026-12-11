"""A cheap ManimGX voice for proxy renders: Kokoro 82M through OpenRouter's speech endpoint.

Used only to iterate on content and layout (select it with SS_VOICE=kokoro, see common.py).
Its cache entries in scenes/voice are keyed by this dataclass's repr, so they never touch
George's. The API key is read from ~/.config/secret-santa-video/openrouter.key at call
time and is never stored.
"""
from __future__ import annotations

import dataclasses
import json
import pathlib
import time
import urllib.error
import urllib.request

import manimgx as m

KEY_FILE = pathlib.Path.home() / ".config" / "secret-santa-video" / "openrouter.key"
URL = "https://openrouter.ai/api/v1/audio/speech"


@dataclasses.dataclass(frozen=True)
class KokoroVoice:
    model: str = "hexgrad/kokoro-82m"
    voice: str = "bm_george"

    def __call__(self, text: str) -> m.Speech:
        body = json.dumps({"model": self.model, "voice": self.voice, "input": text,
                           "response_format": "mp3"}).encode()
        key = KEY_FILE.read_text().strip()
        last: Exception | None = None
        for attempt in range(4):
            req = urllib.request.Request(URL, data=body, headers={
                "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    data = r.read()
                if len(data) > 2000:
                    return m.Speech(data, text=text)
                last = RuntimeError("too little audio")
            except (urllib.error.URLError, TimeoutError) as e:
                last = e
            time.sleep(2 + 3 * attempt)
        raise RuntimeError(f"TTS failed for {text[:40]!r}: {last}")


VOICE = KokoroVoice()
