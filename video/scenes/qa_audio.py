"""QA every narration line: an audio-input model listens and reports differences from
the expected text (missing, added or mispronounced words).

Run:  ../.venv/bin/python qa_audio.py > ../build/qa_audio.txt
"""
import base64
import json
import pathlib
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from voice_gemini import _key
from voice_select import VOICE
from narration import N
KEY = _key()  # round 11: .env first, then ~/.config
FOLDER = pathlib.Path(__file__).parent / "voice"
PROMPT = (
    "You are checking a text-to-speech narration. Expected text:\n<<<{text}>>>\n"
    "Listen to the audio. Does it say exactly the expected text, with correct pronunciation "
    "and no added, skipped or repeated words, and no glitches or long unnatural silences? "
    "Numbers may be spoken in words. Reply with a single line: 'OK' if it matches, otherwise "
    "'ISSUE: ' followed by a short description of each difference."
)


def check(meta: pathlib.Path) -> tuple[str, str]:
    rec = json.loads(meta.read_text())
    audio = meta.with_suffix(rec["suffix"]).read_bytes()
    body = {
        "model": "google/gemini-3.8-flash",
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": PROMPT.format(text=rec["text"])},
            {"type": "input_audio", "input_audio": {"data": base64.b64encode(audio).decode(),
                                                    "format": rec["suffix"].lstrip(".")}},
        ]}],
        "temperature": 0,
    }
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        out = json.load(r)["choices"][0]["message"]["content"].strip()
    return rec["text"], out


def main() -> None:
    # only the current voice's files for the lines the video plays (Ch 9 dropped)
    texts = {t for c, lines in N.items() if c != 9 for t in lines}
    metas = [mt for mt in sorted(FOLDER.glob("*.json"))
             if (r := json.loads(mt.read_text())).get("voice") == repr(VOICE) and r.get("text") in texts]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(check, metas))
    bad = 0
    for (text, verdict), meta in zip(res, metas):
        if not verdict.startswith("OK"):
            bad += 1
            print(f"{meta.stem}\n  TEXT: {text}\n  {verdict}\n")
    print(f"{len(res)} lines checked, {bad} flagged")


if __name__ == "__main__":
    main()
