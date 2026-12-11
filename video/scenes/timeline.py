"""Where each narration line sits in its chapter video, for the recording page.

Runs every chapter scene without drawing (fast), records the scene time at the start and
end of each spoken line, and writes ../audio/timeline.json:

  {"lines": [{"id", "chapter", "k", "text", "start", "end"}, ...]}

`start`/`end` are seconds in build/final/chNN.mp4 as rendered with the current voice.
Run:  ../.venv/bin/python timeline.py
"""
import importlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common  # noqa: E402
from narration import N  # noqa: E402
from voice_mine import line_id  # noqa: E402

MODULES = ["ch00_cold_open", "ch01_rules", "ch02_simulate", "ch03_derangements", "ch04_price",
           "ch05_permanent", "ch06_rooks", "ch07_staircase", "ch08_integral",
           "ch10_favorites", "ch11_recap"]


def main() -> None:
    marks: list[dict] = []
    original = common.Chapter.line

    def logged(self, k, *marks_):  # type: ignore[no-untyped-def]
        t0 = self.time
        sp = common.say(self, N[self.chapter][k], *marks_)
        t1 = self.time
        if self.pause_after_line:
            self.wait(self.pause_after_line)
        text = N[self.chapter][k]
        marks.append({"id": line_id(self.chapter, k, text), "chapter": self.chapter, "k": k,
                      "text": text, "start": round(t0, 3), "end": round(t1, 3),
                      "speech": round(sp.duration, 3)})
        return sp

    common.Chapter.line = logged
    try:
        for name in MODULES:
            mod = importlib.import_module(name)
            cls = next(v for k, v in vars(mod).items()
                       if isinstance(v, type) and issubclass(v, common.Chapter) and v is not common.Chapter)
            cls().render()  # no path: runs the scene without drawing
            print(f"{name}: {sum(1 for x in marks if x['chapter'] == cls.chapter)} lines", flush=True)
    finally:
        common.Chapter.line = original
    marks.sort(key=lambda x: (x["chapter"], x["k"]))
    out = HERE.parent / "audio" / "timeline.json"
    out.write_text(json.dumps({"lines": marks}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(marks)} lines)")


if __name__ == "__main__":
    main()
