#!/usr/bin/env python3
"""Build 48x48 walk spritesheets from the original base64 marche sheets.

Sources: design/03_personnages/marche/{char}/index.html embeds 18 PNGs:
[0] bust portrait (ignored here), [1..6] front, [7..12] side, [13..17] back.
Output: frontend/public/design/sprites/{char}-walk.png
(3 rows x 6 cols of 48x48; row2 padded by repeating its last frame).
Decoding is byte-exact; frames are copied, never redrawn.
Run: python3 docs/floors-3-4/build_walk_spritesheets.py
"""

import base64
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "frontend/public/design/sprites"
FRAME = 48


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for char in ("victor", "lena", "adrian", "emma"):
        html = (ROOT / f"design/03_personnages/marche/{char}/index.html").read_text(errors="ignore")
        imgs = re.findall(r"data:image/png;base64,([A-Za-z0-9+/=]+)", html)
        frames = []
        for i in range(1, 18):
            import io
            frames.append(Image.open(io.BytesIO(base64.b64decode(imgs[i]))).convert("RGBA"))
        rows = [frames[0:6], frames[6:12], frames[12:17] + [frames[16]]]
        sheet = Image.new("RGBA", (6 * FRAME, 3 * FRAME), (0, 0, 0, 0))
        for r, row in enumerate(rows):
            for c, fr in enumerate(row):
                sheet.alpha_composite(fr.resize((FRAME, FRAME), Image.NEAREST), (c * FRAME, r * FRAME))
        dest = OUT / f"{char}-walk.png"
        sheet.save(dest)
        print(dest.relative_to(ROOT), sheet.size)


if __name__ == "__main__":
    main()
