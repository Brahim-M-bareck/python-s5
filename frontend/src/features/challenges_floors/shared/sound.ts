/**
 * Vocabulaire sonore du jeu : ce que l'on entend à chaque moment de l'histoire.
 * Les fichiers sont décrits dans `audio-catalogue.ts` et joués par `audio-engine.ts`.
 *
 * Règle de confidentialité : un son ne dit jamais plus que l'image et le texte. Un chuchotement
 * sonne pareil qu'il mente ou non, un dossier lu aussi, et les pas dans le noir sont un seul
 * fichier. Le petit geste de celui qui ment n'a aucun son : c'est au joueur de le voir.
 */

import type { CueId, LoopId, RoomId } from './audio-catalogue'
import {
  duck, isDucked, play, preload, setBackground, setClockLevel, stop, wake, type ClockLevel,
} from './audio-engine'
import type { BaseView, GameEvent } from './types'

export { clockPhase, isMuted, setHurried, setMuted } from './audio-engine'

export type Floor = 1 | 2
/** Musique d'une scène : calme, tendue, ou silence. */
export type Mood = 'calm' | 'tense' | 'silent'

/** Ce que l'on entend en fond, d'après ce que le joueur voit déjà. */
interface Scenery { floor: Floor | null; dark: boolean; mood: Mood; clock: ClockLevel | null }

const scenery: Scenery = { floor: null, dark: false, mood: 'calm', clock: null }
const ROOM: Record<Floor, RoomId> = { 1: 'ri_dortoir', 2: 'ri_archives' }
const LAMPS: Record<Floor, LoopId> = { 1: 'amb_dortoir', 2: 'amb_archives' }
const MUTE = -120 // boucle en marche mais inaudible
let details: number | undefined

// ------------------------------------------------------------ fond sonore

/** Démarre le son pendant un geste du joueur, et prépare l'étage où il va entrer. */
export function startAudio(floor?: Floor): void {
  if (floor) preload(floor)
  wake()
}

/** Installe le fond d'un étage, d'après l'état officiel. */
export function enterRoom(floor: Floor, dark: boolean): void {
  preload(floor)
  Object.assign(scenery, { floor, dark, clock: null })
  refresh()
  planDetail()
}

/** Dans le noir, les flammes et la musique se taisent et l'horloge devient proche. */
export function setDarkness(dark: boolean): void {
  scenery.dark = dark
  refresh(dark ? 0.5 : 1.5)
}

/** Change la musique sans changer de lieu. */
export function setMood(mood: Mood, fade = 2.5): void {
  scenery.mood = mood
  refresh(fade)
}

/** Choisit la musique d'après l'état public de la partie, à la fin de chaque tour. */
export function followStory(view: BaseView): void {
  setMood(moodOf(view))
}

/** Tension visible par tous : la porte s'ouvre, le temps manque, ou l'on vote. */
export function moodOf({ floor, phase, turn, max_turns }: Pick<BaseView, 'floor' | 'phase' | 'turn' | 'max_turns'>): Mood {
  if (phase === 'vote' || phase === 'last_call' || phase === 'dark') return 'tense'
  const share = turn / max_turns
  if (phase === 'door') return share > 0.3 ? 'tense' : 'calm'
  if (floor === 2 && phase === 'desk') return share > 0.55 ? 'tense' : 'calm'
  return 'calm'
}

/** Quitte la partie : tout s'efface en douceur. */
export function stopAudio(): void {
  Object.assign(scenery, { floor: null, dark: false, mood: 'calm', clock: null })
  window.clearTimeout(details)
  setClockLevel('off')
  setBackground({}, null)
}

/** Applique le décor sonore courant. */
function refresh(fade?: number): void {
  const { floor, dark, mood, clock } = scenery
  if (!floor) return
  // Les deux musiques tournent toujours ensemble : la tension s'ajoute au calme, un peu retiré.
  const level = (wanted: boolean, gain = 0) => (wanted && !dark ? gain : MUTE)
  const tense = mood === 'tense'
  setBackground({
    [LAMPS[floor]]: dark ? MUTE : 0,
    ...(floor === 1 && { amb_noir: dark ? 0 : MUTE }),
    [`mus${floor}_calme`]: level(mood !== 'silent', tense ? -5 : 0),
    [`mus${floor}_tension`]: level(tense),
  }, ROOM[floor], fade)
  // L'horloge n'existe qu'à l'étage 1. Elle revient à l'étage 2 devant la photographie.
  setClockLevel(clock ?? (floor === 1 ? (dark ? 'near' : 'far') : 'off'))
}

/** De loin en loin, un détail de la pièce. Jamais dans le noir, ni pendant un silence voulu. */
function planDetail(): void {
  window.clearTimeout(details)
  details = window.setTimeout(() => {
    const { floor, dark, mood } = scenery
    if (floor && !dark && mood !== 'silent' && !isDucked()) play(floor === 1 ? 'detail_dortoir' : 'detail_archives')
    planDetail()
  }, 16_000 + Math.random() * 22_000)
}

// ------------------------------------------------------------ sons des scènes

const LETTERS: Record<NonNullable<GameEvent['actor']>, CueId> = {
  victor: 'lettre_victor', lena: 'lettre_lena', adrian: 'lettre_adrian', emma: 'lettre_emma',
  axiome: 'lettre_axiome', archivist: 'lettre_archiviste',
}

export const sounds = {
  // Interface et textes
  click: () => play('clic'),
  letter: (speaker: GameEvent['actor']) => play(speaker ? LETTERS[speaker] : 'lettre_recit', { drift: 0.03 }),
  card: () => play('choix_document'),
  gain: () => play('gain', { spacing: 0.2 }),
  loss: () => play('perte', { spacing: 0.2 }),

  // Personnages
  /** Un pas. Ceux des autres sont un peu plus lointains que ceux du joueur. */
  step: (own: boolean) =>
    play(scenery.floor === 2 ? 'pas_archives' : 'pas_pierre', { gain: own ? 0 : -4, drift: 0.04, spacing: 0.07 }),
  whisper: () => { duck(6, 1); play('chuchotement') },
  showCode: () => play('code_montre'),
  fear: () => play('peur'),
  axiome: () => play('axiome_parle'),
  memory: () => { duck(8, 3); play('st_souvenir') },

  // Coffres, serrure et leviers
  locker: () => play('casier_ouvre'),
  smash: () => { duck(8, 1.2); play('casier_force') },
  codeRefused: () => play('casier_refus'),
  insert: () => play('serrure_insere'),
  lockRefused: () => play('serrure_refus'),
  lockComplete: () => { duck(5, 1.4); play('serrure_complete') },
  lever: () => play('levier_tire'),
  leverReleased: () => play('levier_lache'),

  // Porte
  door: (opens: boolean) => {
    stop(opens ? 'porte_descend' : 'porte_monte')
    play(opens ? 'porte_monte' : 'porte_descend', { alone: true })
  },
  slam: () => { duck(12, 1.8); play('porte_claque') },
  /** Un seul coup : la scène en demande trois, au rythme de l'image. */
  knock: () => { duck(8, 0.8); play('coup_verre') },
  saved: () => { duck(8, 4); play('st_reussite') },
  failed: () => { duck(8, 3); play('st_echec') },

  // Lumière et obscurité
  /** Réveil : le premier bracelet s'allume dans la pièce noire. */
  wakeUp: () => { setDarkness(true); play('st_eveil'); play('bracelet_eveil', { delay: 0.15 }) },
  dark: () => play('extinction'),
  light: () => play('rallumage'),
  bracelet: () => play('bracelet_noir'),
  /** Toujours le même fichier, que quelqu'un revienne ou non : le son ne doit rien révéler. */
  footstepsBehindDoor: () => { play('bracelet_noir'); play('pas_derriere_porte', { delay: 0.2 }) },

  // Grands moments
  descent: () => {
    duck(14, 5)
    play('dalle_descente')
    play('st_elimine', { delay: 0.8 })
  },
  letterRevealed: () => { duck(10, 4.5); play('st_lettre') },

  // Archives
  lamp: () => play('lampe_allume'),
  paper: () => play('papier_prend'),
  paperFlies: () => play('papier_vole', { spacing: 0.06 }),
  fileRead: () => play('dossier_lu'),
  shred: () => { duck(5, 1.4); play('broyeur') },
  sign: () => play('signature'),
  stamp: () => { duck(5, 0.8); play('tampon') },
  drawer: () => play('tiroir'),
  forgery: () => { duck(10, 3.5); play('faux_brule'); play('st_echec', { delay: 0.5 }) },
  crate: () => play('caisse'),
  emptyChair: () => { duck(6, 2); play('chaise_vide') },
  tooLate: () => play('trop_tard'),
  vote: () => { duck(8, 2.4); play('st_vote') },
  archivistWakes: () => play('archiviste_eveil'),
  archivist: (angry: boolean) => play(angry ? 'archiviste_colere' : 'archiviste_parle'),

  /** La photographie : la musique se tait et l'horloge de l'étage 1 revient. */
  photo: () => {
    play('st_photo')
    scenery.clock = 'far'
    setMood('silent', 0.6)
  },
  /** La photographie disparaît : l'horloge s'arrête et la pièce reprend. */
  photoEnds: () => {
    scenery.clock = null
    setMood('calm', 3)
  },
}
