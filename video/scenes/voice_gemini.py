"""A ManimGX voice: Gemini TTS through OpenRouter's speech endpoint.

The API key is read at call time (OPENROUTER_KEY in the repo's .env, else
~/.config/secret-santa-video/openrouter.key) and is never stored. ManimGX caches each line's audio in scenes/voice (-> audio/narration),
keyed by this dataclass's repr and the text, so renders after the first need no key.
"""
from __future__ import annotations

import dataclasses
import json
import pathlib
import subprocess
import time
import urllib.error
import urllib.request

import manimgx as m

KEY_FILE = pathlib.Path.home() / ".config" / "secret-santa-video" / "openrouter.key"
ENV_FILE = pathlib.Path(__file__).resolve().parents[2] / ".env"


def _key() -> str:
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            if line.startswith("OPENROUTER_KEY="):
                v = line.split("=", 1)[1].strip().strip("'\"")
                if v:
                    return v
    return KEY_FILE.read_text().strip()
URL = "https://openrouter.ai/api/v1/audio/speech"
STYLE = (
    "You are narrating a calm, warm, curious math explainer video. Speak clearly and "
    "unhurriedly, like a friendly teacher sharing something delightful. Natural pacing, "
    "no exaggerated drama."
)


@dataclasses.dataclass(frozen=True)
class GeminiVoice:
    model: str = "google/gemini-3.8-flash-tts"
    voice: str = "Charon"
    instructions: str = STYLE

    def __call__(self, text: str) -> m.Speech:
        body = json.dumps(
            {
                "model": self.model,
                "voice": self.voice,
                "input": text,
                "instructions": self.instructions,
                "response_format": "pcm",
            }
        ).encode()
        key = _key()
        last: Exception | None = None
        for attempt in range(4):
            req = urllib.request.Request(
                URL,
                data=body,
                headers={
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                },
            )
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    pcm = r.read()
                break
            except (urllib.error.URLError, TimeoutError) as e:  # retry transient errors
                last = e
                time.sleep(2 + 3 * attempt)
        else:
            raise RuntimeError(f"TTS failed for {text[:40]!r}: {last}")
        if len(pcm) < 4800:
            raise RuntimeError(f"TTS returned too little audio for {text[:40]!r}")
        # 24 kHz mono s16le -> MP3 (compact enough to keep in the repo)
        mp3 = subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1",
             "-i", "pipe:0", "-b:a", "96k", "-f", "mp3", "pipe:1"],
            input=pcm, capture_output=True, check=True,
        ).stdout
        return m.Speech(mp3, text=text)


VOICE = GeminiVoice()
# round 11: a warm feminine voice for the final video
SULAFAT = GeminiVoice(voice="Sulafat", instructions=(
    "You are narrating a calm, warm, curious math explainer video. Speak clearly, with a warm "
    "and friendly tone, like a kind teacher sharing something delightful. Natural, lively "
    "pacing, no exaggerated drama."))
