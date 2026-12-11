"""Local recording studio for the narration: a teleprompter that shows each line with
its clip of the video, records takes from the browser microphone, and saves them where
the video pipeline picks them up.

Run (from video/):  .venv/bin/python recorder/server.py      then open http://127.0.0.1:8765
Listens on 127.0.0.1 only. Uses only the Python standard library and ffmpeg.

Takes:  audio/recordings/raw/<id>.<n>.webm   every take, as recorded (never deleted)
        audio/recordings/<id>.wav            the current take, processed (48 kHz mono,
                                             high-pass, edges trimmed, loudness levelled)
"""
from __future__ import annotations

import http.server
import json
import pathlib
import re
import subprocess
import sys
import urllib.parse

VIDEO = pathlib.Path(__file__).resolve().parent.parent
HERE = VIDEO / "recorder"
REC = VIDEO / "audio" / "recordings"
RAW = REC / "raw"
FINAL = VIDEO / "build" / "final"
NARRATION = VIDEO / "audio" / "narration"
TIMELINE = VIDEO / "audio" / "timeline.json"
ID_RE = re.compile(r"^c\d\d-l\d\d-[0-9a-f]{8}$")

FILTER = ("highpass=f=70,"
          "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.12,"
          "areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.2,areverse,"
          "loudnorm=I=-19:TP=-2:LRA=9")


def duration(path: pathlib.Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        return 0.0


def george_file(text: str) -> pathlib.Path | None:
    for meta in NARRATION.glob("*.json"):
        try:
            rec = json.loads(meta.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if rec.get("text") == text and "ElevenVoice" in rec.get("voice", ""):
            return meta.with_suffix(rec["suffix"])
    return None


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:  # quieter console
        if "/api/save" in (args[0] if args else ""):
            sys.stderr.write("saved: " + (args[0] if args else "") + "\n")

    # -- helpers
    def send_json(self, obj: object, code: int = 200) -> None:
        data = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def send_file(self, path: pathlib.Path, ctype: str) -> None:
        if not path.is_file():
            self.send_error(404)
            return
        size = path.stat().st_size
        start, end = 0, size - 1
        rng = self.headers.get("Range")
        if rng and (m := re.match(r"bytes=(\d*)-(\d*)", rng)):
            if m.group(1):
                start = int(m.group(1))
                if m.group(2):
                    end = min(int(m.group(2)), size - 1)
            elif m.group(2):
                start = max(0, size - int(m.group(2)))
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with path.open("rb") as fh:
            fh.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = fh.read(min(1 << 16, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return
                left -= len(chunk)

    # -- routes
    def do_GET(self) -> None:
        path = urllib.parse.urlparse(self.path).path
        if path in ("/", "/index.html"):
            return self.send_file(HERE / "index.html", "text/html; charset=utf-8")
        if path == "/api/lines":
            if not TIMELINE.exists():
                return self.send_json({"error": "run scenes/timeline.py first"}, 500)
            lines = json.loads(TIMELINE.read_text(encoding="utf-8"))["lines"]
            for ln in lines:
                wav = REC / f"{ln['id']}.wav"
                ln["take"] = round(duration(wav), 2) if wav.exists() else None
                ln["takes"] = len(list(RAW.glob(f"{ln['id']}.*.webm")))
                ln["video"] = (FINAL / f"ch{ln['chapter']:02d}.mp4").exists()
            return self.send_json({"lines": lines})
        if m := re.match(r"^/video/ch(\d\d)\.mp4$", path):
            return self.send_file(FINAL / f"ch{m.group(1)}.mp4", "video/mp4")
        if m := re.match(r"^/take/([\w-]+)\.wav$", path):
            if ID_RE.match(m.group(1)):
                return self.send_file(REC / f"{m.group(1)}.wav", "audio/wav")
        if m := re.match(r"^/george/([\w-]+)$", path):
            lines = json.loads(TIMELINE.read_text(encoding="utf-8"))["lines"]
            ln = next((x for x in lines if x["id"] == m.group(1)), None)
            g = george_file(ln["text"]) if ln else None
            if g:
                return self.send_file(g, "audio/mpeg")
        self.send_error(404)

    def do_POST(self) -> None:
        path = urllib.parse.urlparse(self.path).path
        m = re.match(r"^/api/save/([\w-]+)$", path)
        if not m or not ID_RE.match(m.group(1)):
            return self.send_error(400)
        lid = m.group(1)
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0 or n > 200_000_000:
            return self.send_error(400)
        body = self.rfile.read(n)
        RAW.mkdir(parents=True, exist_ok=True)
        k = len(list(RAW.glob(f"{lid}.*.webm"))) + 1
        raw = RAW / f"{lid}.{k}.webm"
        raw.write_bytes(body)
        out = REC / f"{lid}.wav"
        tmp = REC / f".{lid}.tmp.wav"
        res = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(raw), "-af", FILTER,
                              "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(tmp)],
                             capture_output=True, text=True)
        if res.returncode != 0 or duration(tmp) < 0.3:
            tmp.unlink(missing_ok=True)
            return self.send_json({"ok": False, "error": (res.stderr or "take too short or silent")[-300:]}, 400)
        tmp.replace(out)
        self.send_json({"ok": True, "take": round(duration(out), 2), "takes": k})


def main() -> None:
    REC.mkdir(parents=True, exist_ok=True)
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Recording studio: http://127.0.0.1:{port}  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
