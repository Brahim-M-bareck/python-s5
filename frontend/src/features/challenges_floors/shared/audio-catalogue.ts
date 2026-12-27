/**
 * Catalogue des sons : fichiers, niveaux et place dans la pièce. Aucune règle de jeu ici.
 *
 * `gains` donne un réglage en décibels par variante. Il vient d'une mesure de chaque fichier, pour
 * que toutes les variantes d'un même son aient la même force. `room` est la part envoyée dans la
 * réverbération de l'étage. Les auteurs et licences sont dans assets/public/audio/CREDITS.md.
 */

export type Folder = 'commun' | 'etage_1' | 'etage_2'

export interface Cue {
  folder: Folder
  /** Un nombre par variante. Le fichier s'appelle `nom`, ou `nom_1`, `nom_2`… s'il y en a plusieurs. */
  gains: readonly number[]
  room: number
  /** Extension : les sons très courts restent en WAV, sans le silence ajouté par le MP3. */
  type?: 'wav'
}

const cue = (folder: Folder, gains: readonly number[], room: number, type?: 'wav'): Cue =>
  ({ folder, gains, room, type })

export const CUES = {
  // Interface et textes : communs aux deux étages
  clic: cue('commun', [-14.8, -12.5, -11.7], 0.08),
  gain: cue('commun', [-17.3, -18.0, -17.0], 0.15),
  perte: cue('commun', [-15.9, -17.1, -15.9], 0.15),
  peur: cue('commun', [-18.3, -17.8], 0.15),
  lettre_victor: cue('commun', [-18.7, -18.9, -22.5, -19.9], 0.04, 'wav'),
  lettre_lena: cue('commun', [-23.9, -22.1, -22.6, -22.6], 0.04, 'wav'),
  lettre_adrian: cue('commun', [-18.9, -21.6, -23.6, -22.0], 0.04, 'wav'),
  lettre_emma: cue('commun', [-23.4, -24.7, -22.2, -22.2], 0.04, 'wav'),
  lettre_axiome: cue('commun', [-23.3, -22.7, -23.9, -22.9], 0.04, 'wav'),
  lettre_recit: cue('commun', [-26.8, -23.0, -25.5, -22.7], 0.04, 'wav'),
  axiome_parle: cue('commun', [-18.0, -18.3], 0.4),
  // Porte, vitre et horloge : communes aux deux étages
  porte_monte: cue('commun', [-4.3, -2.2], 0.28),
  porte_descend: cue('commun', [-4.7], 0.28),
  coup_verre: cue('commun', [-6.0, -5.0, -5.8], 0.4),
  dalle_descente: cue('commun', [-4.9], 0.4),
  horloge_tic: cue('commun', [-19.4, -19.0, -18.8], 0.2),
  horloge_toc: cue('commun', [-19.7, -20.6, -20.8], 0.2),
  // Moments du récit communs
  st_souvenir: cue('commun', [-13.9], 0),
  st_elimine: cue('commun', [-12.0], 0),
  st_reussite: cue('commun', [-14.0], 0),
  st_echec: cue('commun', [-13.0], 0),
  // Étage 1 : gestes et objets
  pas_pierre: cue('etage_1', [-11.7, -12.5, -12.2, -10.8, -11.6, -12.5], 0.22),
  casier_ouvre: cue('etage_1', [-4.1, -6.6, -5.0], 0.28),
  casier_force: cue('etage_1', [-5.5, -5.5], 0.4),
  casier_refus: cue('etage_1', [-9.8, -9.6], 0.28),
  serrure_insere: cue('etage_1', [-2.6, -6.0], 0.28),
  serrure_refus: cue('etage_1', [-12.0, -6.1], 0.28),
  serrure_complete: cue('etage_1', [-3.8], 0.4),
  levier_tire: cue('etage_1', [-9.6, -6.5], 0.28),
  levier_lache: cue('etage_1', [-5.3], 0.28),
  porte_claque: cue('etage_1', [-1.2], 0.4),
  pas_derriere_porte: cue('etage_1', [-13.6], 0),
  extinction: cue('etage_1', [-9.4], 0.28),
  rallumage: cue('etage_1', [-12.3], 0.28),
  // Étage 1 : bracelets, chuchotements et récit
  bracelet_noir: cue('etage_1', [-25.0], 0.28),
  bracelet_eveil: cue('etage_1', [-23.1], 0.28),
  code_montre: cue('etage_1', [-15.7, -14.6], 0.28),
  chuchotement: cue('etage_1', [-14.2, -16.7, -16.0], 0.28),
  st_lettre: cue('etage_1', [-11.8], 0),
  st_eveil: cue('etage_1', [-12.5], 0),
  detail_dortoir: cue('etage_1', [-26.6, -28.6, -21.6, -26.6], 0),
  // Étage 2 : gestes et objets
  pas_archives: cue('etage_2', [-13.4, -11.5, -13.7, -14.6, -12.9, -11.0], 0.22),
  lampe_allume: cue('etage_2', [-15.1, -9.6, -11.9], 0.28),
  papier_prend: cue('etage_2', [-9.3, -8.5, -11.9, -9.6], 0.28),
  papier_vole: cue('etage_2', [-12.8, -15.4, -10.3], 0.28),
  dossier_lu: cue('etage_2', [-9.8, -5.9], 0.28),
  signature: cue('etage_2', [-9.8, -15.7], 0.28),
  tampon: cue('etage_2', [-5.5, -3.6], 0.28),
  tiroir: cue('etage_2', [-6.9, -7.7], 0.28),
  faux_brule: cue('etage_2', [-7.3], 0.28),
  broyeur: cue('etage_2', [-6.4], 0.28),
  caisse: cue('etage_2', [-10.0], 0.28),
  chaise_vide: cue('etage_2', [-21.7], 0.28),
  choix_document: cue('etage_2', [-10.7, -6.0, -10.2], 0.08),
  trop_tard: cue('etage_2', [-12.7], 0.28),
  // Étage 2 : archiviste et récit
  lettre_archiviste: cue('etage_2', [-20.1, -20.1, -21.7, -19.6], 0.04, 'wav'),
  archiviste_parle: cue('etage_2', [-12.5, -12.5, -12.8], 0.28),
  archiviste_colere: cue('etage_2', [-13.2, -13.3], 0.28),
  archiviste_eveil: cue('etage_2', [-12.6], 0.28),
  st_photo: cue('etage_2', [-12.1], 0),
  st_vote: cue('etage_2', [-12.1], 0),
  detail_archives: cue('etage_2', [-25.0, -24.9, -25.0, -28.3], 0.28),
} satisfies Record<string, Cue>

export type CueId = keyof typeof CUES

/** Boucle : le contenu commence à 0,5 s. Avant et après, le fichier déborde pour cacher la jointure. */
export interface Loop { folder: Folder; gain: number; length: number }

export const LOOP_START = 0.5
const loop = (folder: Folder, gain: number, length: number): Loop => ({ folder, gain, length })

export const LOOPS = {
  amb_dortoir: loop('etage_1', -18.8, 44),
  amb_noir: loop('etage_1', -26.9, 32),
  amb_archives: loop('etage_2', -13.5, 48),
  mus1_calme: loop('etage_1', -16.4, 64),
  mus1_tension: loop('etage_1', -13.7, 64),
  mus2_calme: loop('etage_2', -17.2, 64),
  mus2_tension: loop('etage_2', -11.4, 64),
} satisfies Record<string, Loop>

export type LoopId = keyof typeof LOOPS

/** Empreinte de chaque pièce, utilisée par la réverbération. `gain` rend son énergie neutre. */
export const ROOMS = {
  ri_dortoir: { folder: 'etage_1', gain: -25.7 },
  ri_archives: { folder: 'etage_2', gain: -20.7 },
} as const

export type RoomId = keyof typeof ROOMS

/** Tous les fichiers d'un étage. Ils sont chargés ensemble : le réseau ne révèle donc rien. */
export function filesOf(floor: 1 | 2): string[] {
  const wanted = (folder: Folder) => folder === 'commun' || folder === `etage_${floor}`
  const effects = (Object.entries(CUES) as [CueId, Cue][])
    .filter(([, { folder }]) => wanted(folder))
    .flatMap(([id, { gains }]) => gains.map((_, index) => fileOf(id, index)))
  const rooms = (Object.keys(ROOMS) as RoomId[]).filter((id) => wanted(ROOMS[id].folder)).map(roomFile)
  const loops = (Object.keys(LOOPS) as LoopId[]).filter((id) => wanted(LOOPS[id].folder)).map(loopFile)
  return [...rooms, ...effects, ...loops] // les plus lourds en dernier
}

/** Fichier d'une variante. */
export function fileOf(id: CueId, variant: number): string {
  const { folder, gains, type }: Cue = CUES[id]
  return `${folder}/${id}${gains.length > 1 ? `_${variant + 1}` : ''}.${type ?? 'mp3'}`
}

export const loopFile = (id: LoopId): string => `${LOOPS[id].folder}/${id}.mp3`
export const roomFile = (id: RoomId): string => `${ROOMS[id].folder}/${id}.wav`
