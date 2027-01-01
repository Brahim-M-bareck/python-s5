/** Plan provisoire du Tribunal (1376 × 768), en attendant P2-01. */

import { FloorPlan, box, type Point } from '../shared/floor-plan'
import type { CharacterId } from './types'

export const DOOR = { left: 640, top: 54, width: 96, height: 100 }
const DOORWAY = box(640, 64, 736, 154)
export const PLAN = new FloorPlan(
  1376, 768,
  [box(70, 200, 1304, 704), box(448, 128, 928, 336)],
  [
    box(552, 158, 824, 272), // bureau sur l'estrade
    box(416, 296, 472, 390), box(568, 296, 624, 390),
    box(752, 296, 816, 390), box(904, 296, 960, 390), // consoles
    box(192, 272, 288, 352), box(1088, 272, 1184, 352),
    box(192, 548, 288, 640), box(1088, 548, 1184, 640), // tables rondes
  ],
  DOORWAY,
)

export const EXIT = { x: 688, y: 112 }
export const TERMINAL = { x: 592, y: 432 }
export const HOMES: Record<CharacterId, Point> = {
  victor: { x: 432, y: 496 }, lena: { x: 592, y: 560 },
  adrian: { x: 784, y: 560 }, emma: { x: 944, y: 496 },
}
export const LAMPS = [
  { x: 496, y: 100, r: 220 }, { x: 880, y: 100, r: 220 },
  { x: 88, y: 280, r: 200 }, { x: 1288, y: 280, r: 200 },
  { x: 88, y: 520, r: 200 }, { x: 1288, y: 520, r: 200 },
]
