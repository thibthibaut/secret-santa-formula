"""A proxy voice from a local OpenAI-compatible speech server (SS_VOICE=local).

The server's base URL is read from the environment variable SS_TTS_URL (for example the
Voicebox test instance on this machine); it is not stored here because the address is
temporary. No key is needed. Cache entries are keyed by this dataclass's repr, so they never
mix with George's or the OpenRouter Kokoro lines.
"""
from __future__ import annotations

import dataclasses
import json
import os
import time
import urllib.error
import urllib.request

import manimgx as m


@dataclasses.dataclass(frozen=True)
class LocalVoice:
    model: str = "kokoro"
    voice: str = "Heart"

    def __call__(self, text: str) -> m.Speech:
        base = os.environ.get("SS_TTS_URL")
        if not base:
            raise RuntimeError("SS_VOICE=local needs SS_TTS_URL (the speech server's base URL)")
        body = json.dumps({"model": self.model, "voice": self.voice, "input": text,
                           "response_format": "mp3"}).encode()
        last: Exception | None = None
        for attempt in range(3):
            req = urllib.request.Request(base.rstrip("/") + "/v1/audio/speech", data=body,
                                         headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    data = r.read()
                if len(data) > 2000:
                    return m.Speech(data, text=text)
                last = RuntimeError(f"short response ({len(data)} bytes)")
            except (urllib.error.URLError, TimeoutError) as e:
                last = e
            time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"TTS failed for {text[:40]!r}: {last}")


VOICE = LocalVoice()
