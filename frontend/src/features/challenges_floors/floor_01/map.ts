/** Plan de l'étage 1 : meubles et endroits importants, en pixels. */

import { FloorPlan, box, type Point } from '../shared/floor-plan'
import type { CharacterId } from './types'

export const DOOR = { left: 600, top: 388, width: 176, height: 172 }

export const PLAN = new FloorPlan(
  1376,
  1168,
  [
    box(300, 190, 1076, 384), // palier
    box(76, 576, 1300, 1096), // dortoir
  ],
  [
    box(70, 500, 370, 765), box(70, 795, 370, 975), // lits de gauche
    box(232, 945, 336, 1048), box(70, 975, 215, 1110), // coffre et caisses
    box(1008, 500, 1305, 765), box(1008, 795, 1305, 985), // lits de droite
    box(1040, 945, 1144, 1048), box(1170, 985, 1305, 1110), // coffre et tonneaux
    box(70, 765, 155, 795), box(1222, 765, 1305, 795), // tables de nuit
    box(378, 500, 526, 666), box(838, 500, 1002, 642), // sacs, tonneaux
    box(585, 700, 790, 918), box(800, 798, 864, 882), box(655, 888, 722, 968), // table, tabourets
    box(400, 980, 650, 1112), // cinquième lit
  ],
  box(624, 384, 752, 576), // embrasure de la porte
)

/** Endroits où l'on se place pour agir. */
export const SPOTS = {
  lever: { x: 592, y: 624 },
  lock: { x: 720, y: 592 },
  door: { x: 688, y: 624 },
  table: { x: 560, y: 784 },
  threshold: { x: 592, y: 368 },
  stairs: { x: 688, y: 208 },
} satisfies Record<string, Point>

/** Autour du levier du seuil : une place par personne revenue en même temps. */
export const THRESHOLD_SPOTS: Point[] = [SPOTS.threshold, { x: 496, y: 368 }, { x: 656, y: 336 }]

/** Lettre N dans le levier du seuil, puis dans le bois du cinquième lit. */
export const LETTERS: Point[] = [{ x: 548, y: 352 }, { x: 525, y: 1081 }]

/** Devant chaque coffre ; c'est aussi la place de départ de son propriétaire. */
export const LOCKER_SPOTS: Record<CharacterId, Point> = {
  victor: { x: 304, y: 784 },
  adrian: { x: 1072, y: 784 },
  lena: { x: 368, y: 1008 },
  emma: { x: 1072, y: 1072 },
}

/** Coin de la partie intérieure des coffres, cachée tant qu'ils sont fermés. */
export const LOCKER_LIDS: Record<CharacterId, Point> = {
  victor: { x: 244, y: 692 },
  adrian: { x: 1036, y: 692 },
  lena: { x: 231, y: 975 },
  emma: { x: 1041, y: 975 },
}

/** Places d'attente sur le palier, loin du levier du seuil. */
export const LANDING_SPOTS: Record<CharacterId, Point> = {
  victor: { x: 880, y: 272 },
  lena: { x: 784, y: 304 },
  adrian: { x: 976, y: 304 },
  emma: { x: 496, y: 272 },
}

/** Places d'attente devant la porte, assez écartées pour que personne ne se superpose. */
export const WAITING_SPOTS: Record<CharacterId, Point> = {
  victor: { x: 432, y: 720 },
  emma: { x: 528, y: 720 },
  adrian: { x: 816, y: 720 },
  lena: { x: 912, y: 720 },
}
