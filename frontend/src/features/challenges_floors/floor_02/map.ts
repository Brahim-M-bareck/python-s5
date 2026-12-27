/** Plan de la salle d'archives, en pixels. */

import { FloorPlan, box, type Point } from '../shared/floor-plan'
import type { CharacterId } from './types'

export const DOOR = { left: 168, top: 107, width: 176, height: 172 }

/** Coin haut gauche des cinq chaises. */
export const CHAIRS: Point[] = [
  { x: 420, y: 560 }, { x: 540, y: 590 }, { x: 652, y: 600 }, { x: 764, y: 590 }, { x: 884, y: 560 },
]

/** Chaise de chacun. Celle du milieu n'appartient à personne : ils sont entrés à cinq. */
export const CHAIR_OF: Record<CharacterId, Point> = {
  victor: CHAIRS[0], lena: CHAIRS[1], emma: CHAIRS[3], adrian: CHAIRS[4],
}

export const PLAN = new FloorPlan(
  1376,
  950,
  [box(136, 288, 1240, 896)],
  [
    box(405, 270, 505, 356), // échelle
    box(440, 320, 940, 514), // bureau et meubles
    box(896, 250, 1256, 362), // broyeur
    ...CHAIRS.map(({ x, y }) => box(x + 6, y + 60, x + 66, y + 96)),
    box(88, 590, 236, 910), box(250, 825, 386, 910), // caisses et livres
    box(1050, 735, 1290, 910), box(1130, 590, 1290, 910), // caisses et tonneaux
  ],
  box(192, 176, 320, 288), // passage de la sortie
)

export const SPOTS = {
  entrance: { x: 688, y: 872 },
  shredder: { x: 1072, y: 400 },
  exit: { x: 272, y: 304 },
  beyond: { x: 272, y: 208 },
  machine: { x: 690, y: 285 }, // braises de l'archiviste
  tray: { x: 666, y: 397 }, // premier document proposé, devant le registre ouvert
  drawers: { x: 560, y: 120 },
  box: { x: 1010, y: 672 }, // boîte 7 : sol dégagé, à droite des chaises
} satisfies Record<string, Point>

/** Écart entre deux documents posés sur le bureau. */
export const TRAY_STEP = 44

/** Ce qui doit rester visible pendant les tours du bureau : l'archiviste, le plateau et les places. */
export const DESK_FRAME = box(440, 168, 940, 452)

/** File devant la sortie, du plus proche au dernier. */
export const QUEUE: Point[] = [
  { x: 272, y: 304 }, { x: 272, y: 368 }, { x: 304, y: 432 }, { x: 336, y: 496 },
]

/**
 * Place de chacun devant le bureau, entre les chaises. Un pas en arrière du meuble : les têtes et
 * les noms ne cachent pas les documents posés.
 */
export const DESK_SPOTS: Record<CharacterId, Point> = {
  victor: { x: 496, y: 560 }, lena: { x: 624, y: 560 },
  emma: { x: 752, y: 560 }, adrian: { x: 880, y: 560 },
}

/** Places d'attente, derrière les chaises. */
export const HOME_SPOTS: Record<CharacterId, Point> = {
  victor: { x: 432, y: 720 }, lena: { x: 592, y: 752 },
  emma: { x: 784, y: 752 }, adrian: { x: 944, y: 720 },
}
