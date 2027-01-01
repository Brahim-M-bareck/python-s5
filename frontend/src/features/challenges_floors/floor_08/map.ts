/** Salle de données provisoire (maquette locale, sans contenu de dossier). */

import { FloorPlan, box, type Point } from '../shared/floor-plan'
import type { CharacterId } from './types'

export const DOOR = { left: 608, top: 48, width: 160, height: 144 }
export const PLAN = new FloorPlan(
  1376, 768,
  [box(64, 240, 1312, 712), box(592, 176, 784, 320)],
  [box(112, 64, 448, 272), box(912, 64, 1264, 272),
    box(112, 448, 448, 640), box(960, 448, 1264, 640)],
  box(608, 48, 768, 192),
)
export const EXIT = { x: 688, y: 112 }
export const STATIONS: Record<string, Point> = {
  station_victor: { x: 432, y: 304 }, station_lena: { x: 1232, y: 304 },
  station_adrian: { x: 432, y: 688 }, station_emma: { x: 1008, y: 688 },
}
export const HOMES: Record<CharacterId, Point> = {
  victor: { x: 528, y: 368 }, lena: { x: 848, y: 368 },
  adrian: { x: 528, y: 528 }, emma: { x: 848, y: 528 },
}
export const LAMPS = [
  { x: 528, y: 100, r: 220 }, { x: 848, y: 100, r: 220 },
  { x: 72, y: 320, r: 200 }, { x: 1304, y: 320, r: 200 },
  { x: 72, y: 512, r: 200 }, { x: 1304, y: 512, r: 200 },
]
