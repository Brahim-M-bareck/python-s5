#!/usr/bin/env python3
"""Extract the original character portraits (base64-embedded in the Stitch
HTML exports) without altering the source images.

Sources: design/03_personnages/portraits/{victor,lena,adrian,emma}/index.html
Each file embeds 8 expressions in order: 0 NEUTRE, 1 SOURIANT, 2 EN COLERE,
3 EFFRAYE, 4 MEFIANT, 5 TRISTE, 6 TRAHISON, 7 RESIGNE (128x128 PNG).
All 8 expressions per character are copied into the web client
(frontend/public/design/characters/{char}-{slug}.png) — decoding is
byte-exact (base64). The UI picks NEUTRE by default, SOURIANT/MEFIANT/
TRISTE according to the revealed outcome.
Run: python3 docs/floors-3-4/extract_character_portraits.py
"""

import base64
import hashlib
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "frontend/public/design/characters"
EXPRESSIONS = ["neutre", "souriant", "colere", "effraye",
               "mefiant", "triste", "trahison", "resigne"]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for char in ("victor", "lena", "adrian", "emma"):
        html = (ROOT / f"design/03_personnages/portraits/{char}/index.html").read_text(errors="ignore")
        imgs = re.findall(r"data:image/png;base64,([A-Za-z0-9+/=]+)", html)
        assert len(imgs) >= 8, f"{char}: expected 8 portraits, found {len(imgs)}"
        for slug, encoded in zip(EXPRESSIONS, imgs[:8]):
            data = base64.b64decode(encoded)
            dest = OUT / f"{char}-{slug}.png"
            dest.write_bytes(data)
            print(f"{dest.relative_to(ROOT)}  {len(data)} bytes  sha256={hashlib.sha256(data).hexdigest()[:12]}")


if __name__ == "__main__":
    main()
