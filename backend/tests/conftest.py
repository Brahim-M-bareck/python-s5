"""Rend le code de `src/` et les outils de test importables."""

import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path[:0] = [str(ROOT.parent / "src"), str(ROOT / "unit" / "challenges" / "floor_01")]
