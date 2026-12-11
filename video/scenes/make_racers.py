"""Cut the banana racers sheet into one sprite per racer with a blank number plate.

Writes assets/racer_{k}.png (k = 1..8, as numbered on the sheet) and assets/racers.json
(plate and eye centers as fractions of the sprite, and the body color), so scenes can
print any label on the plate. Also copies the channel logo to assets/logo_banana.png.

Run once:  ../.venv/bin/python make_racers.py SHEET.png LOGO.png
"""
import json
import pathlib
import shutil
import sys

import numpy as np
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"


def segments(mask_cols: np.ndarray) -> list[tuple[int, int]]:
    runs, start = [], None
    for x, v in enumerate(mask_cols):
        if v and start is None:
            start = x
        if not v and start is not None:
            runs.append((start, x))
            start = None
    if start is not None:
        runs.append((start, len(mask_cols)))
    return runs


def main(sheet: str, logo: str) -> None:
    OUT.mkdir(exist_ok=True)
    a = np.array(Image.open(sheet).convert("RGBA"))
    opaque = a[..., 3] > 40
    meta = {}
    for k, (x0, x1) in enumerate(segments(opaque.sum(0) > 3), start=1):
        sub = a[:, x0:x1]
        rows = np.where(opaque[:, x0:x1].sum(1) > 0)[0]
        sub = sub[rows[0]:rows[-1] + 1].copy()
        h, w = sub.shape[:2]
        rgb = sub[..., :3].astype(int)
        al = sub[..., 3]
        white = (rgb.min(-1) > 215) & (al > 200)
        # plate: rows and columns (in the lower band) that are densely white
        yy, xx = np.nonzero(white)
        band = np.zeros_like(white)
        band[int(0.55 * h):int(0.9 * h)] = True
        wb = white & band
        prow = np.where(wb.sum(1) > 0.22 * w)[0]
        y0, y1 = prow.min(), prow.max()
        pcol = np.where(wb[y0:y1 + 1].sum(0) > 0.35 * (y1 - y0))[0]
        xa, xb = pcol.min(), pcol.max()
        # blank the digit: dark pixels well inside the plate become plate-white
        iy0, iy1 = int(y0 + 0.18 * (y1 - y0)), int(y1 - 0.12 * (y1 - y0))
        ix0, ix1 = int(xa + 0.22 * (xb - xa)), int(xb - 0.22 * (xb - xa))
        plate_white = np.median(rgb[y0:y1 + 1, xa:xb + 1][white[y0:y1 + 1, xa:xb + 1]], axis=0)
        box = sub[iy0:iy1, ix0:ix1]
        dark = box[..., :3].min(-1) < 225
        box[dark, :3] = plate_white
        # eyes: white pixels in the upper-middle band
        sel_e = (yy > 0.25 * h) & (yy < 0.58 * h)
        ey, ex = yy[sel_e].mean(), xx[sel_e].mean()
        # body color: median of saturated opaque pixels
        sat = (rgb.max(-1) - rgb.min(-1) > 80) & (al > 200)
        body = np.median(rgb[sat], axis=0).astype(int)
        Image.fromarray(sub).save(OUT / f"racer_{k}.png")
        meta[k] = {
            "w": int(w), "h": int(h),
            "plate": [float((xa + xb) / 2 / w), float((y0 + y1) / 2 / h)],
            "plate_size": [float((xb - xa) / w), float((y1 - y0) / h)],
            "eyes": [float(ex / w), float(ey / h)],
            "color": "#{:02X}{:02X}{:02X}".format(*body),
        }
    (OUT / "racers.json").write_text(json.dumps(meta, indent=1) + "\n")
    shutil.copy(logo, OUT / "logo_banana.png")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
