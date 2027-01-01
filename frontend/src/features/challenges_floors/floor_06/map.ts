/**
 * Plan du vestiaire de l'étage 6, en pixels de `room.png` (1376 × 768). Carte provisoire, en
 * attendant la carte Tiled de P2-01. Les endroits sont des centres de cases de 32 px.
 */

import { FloorPlan, box, type Point } from '../shared/floor-plan'
import type { CharacterId } from './types'

/** Grille du sas, au milieu du mur du haut. */
export const DOOR = { left: 618, top: 70, width: 144, height: 130 }
const DOORWAY = box(640, 140, 740, 212)

export const PLAN = new FloorPlan(
  1376,
  768,
  [box(70, 210, 1312, 704)],
  [
    box(120, 110, 356, 272), // vestiaire des protections
    box(1176, 300, 1312, 490), // poste de financement
  ],
  DOORWAY,
)

/** Cases du vestiaire, de gauche à droite : une protection gratuite par case. */
export const SLOTS: Point[] = [{ x: 172, y: 205 }, { x: 240, y: 205 }, { x: 308, y: 205 }]
export const LOCKER = { x: 240, y: 304 }
export const TERMINAL = { x: 1136, y: 400 }
export const EXIT = { x: 688, y: 176 }

/** Places d'attente, dans l'ordre des rôles. */
export const HOMES: Record<CharacterId, Point> = {
  victor: { x: 464, y: 464 }, lena: { x: 592, y: 528 }, adrian: { x: 784, y: 528 }, emma: { x: 912, y: 464 },
}

/** Lanternes murales : elles donnent la lumière de la pièce. */
export const LAMPS = [
  { x: 445, y: 105, r: 230 }, { x: 928, y: 105, r: 230 }, { x: 100, y: 375, r: 210 },
  { x: 1272, y: 240, r: 210 }, { x: 1272, y: 520, r: 210 },
]
