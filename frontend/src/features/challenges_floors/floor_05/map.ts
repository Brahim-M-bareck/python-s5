/**
 * Plan des deux zones du labyrinthe, en pixels de `room.png` (1376 × 768). Carte provisoire, en
 * attendant la carte Tiled de P2-01. Les endroits sont des centres de cases de 32 px.
 */

import { FloorPlan, box, type Point } from '../shared/floor-plan'
import type { CharacterId, ConsoleId, Zone } from './types'

/** Porte de la sortie commune, en haut de la zone A. */
export const DOOR = { left: 304, top: 55, width: 82, height: 90 }

/** Passage entre les zones : fermé, sauf pour un survivant seul ou à la sortie. */
export const PASSAGE = box(600, 360, 780, 426)

export const PLAN = new FloorPlan(
  1376,
  768,
  [box(70, 160, 600, 704), box(780, 160, 1312, 704)],
  [
    box(282, 300, 410, 462), // socle de la console A
    box(968, 300, 1094, 462), // socle de la console B
    box(92, 330, 180, 420), box(1196, 330, 1284, 420), // radios
  ],
  PASSAGE,
)

export const CONSOLE_AT: Record<ConsoleId, Point> = {
  console_a: { x: 346, y: 380 }, console_b: { x: 1031, y: 380 },
}
/** Où l'on se tient pour lire un indice, parler à la radio ou taper un code. */
export const SPOTS: Record<'clue' | 'radio' | 'console', Record<Zone, Point>> = {
  clue: { A: { x: 176, y: 304 }, B: { x: 1200, y: 304 } },
  radio: { A: { x: 240, y: 400 }, B: { x: 1136, y: 400 } },
  console: { A: { x: 336, y: 496 }, B: { x: 1040, y: 496 } },
}
export const EXIT = { x: 336, y: 176 }

/** Places d'attente de chaque zone, dans l'ordre de ses occupants. */
export const HOMES: Record<Zone, Point[]> = {
  A: [{ x: 240, y: 592 }, { x: 464, y: 592 }, { x: 336, y: 656 }, { x: 176, y: 528 }],
  B: [{ x: 912, y: 592 }, { x: 1136, y: 592 }, { x: 1040, y: 656 }, { x: 1232, y: 528 }],
}

/** Lanternes murales : elles donnent la lumière de la pièce. */
export const LAMPS = [
  { x: 250, y: 92, r: 220 }, { x: 436, y: 92, r: 220 }, { x: 64, y: 300, r: 200 },
  { x: 64, y: 488, r: 200 }, { x: 578, y: 256, r: 180 }, { x: 578, y: 490, r: 180 },
  { x: 206, y: 688, r: 180 }, { x: 482, y: 688, r: 180 }, { x: 940, y: 92, r: 220 },
  { x: 1124, y: 92, r: 220 }, { x: 1312, y: 300, r: 200 }, { x: 1312, y: 488, r: 200 },
  { x: 796, y: 256, r: 180 }, { x: 796, y: 490, r: 180 }, { x: 892, y: 688, r: 180 },
  { x: 1166, y: 688, r: 180 },
]

export const WHO: CharacterId[] = ['victor', 'lena', 'adrian', 'emma']
