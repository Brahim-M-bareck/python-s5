/** Types communs aux étages : ils décrivent les réponses du serveur. */

import type { Text } from './language'

export type CharacterId = 'victor' | 'lena' | 'adrian' | 'emma'
export type Impression = 'ALLY' | 'NEUTRAL' | 'WARY' | 'HOSTILE'

export interface GameOption {
  id: string
  label: Text
  hint: Text
  place: string // endroit de la pièce où se rendre
  target: CharacterId | null
  document?: string | null // étage 2 seulement
  automatic?: boolean // aucune décision à prendre : la page joue cette action elle-même
}

/** Informations publiques présentes à tous les étages. */
export interface BaseCharacter {
  id: CharacterId
  name: Text
  points: number
  eliminated: boolean
  impression: Impression | null
}

export interface BaseView {
  floor: number
  version: number
  phase: string
  turn: number
  max_turns: number
  rule: Text
  stakes?: Text
  player: CharacterId
  characters: BaseCharacter[]
  options: GameOption[]
  can_continue: boolean
}

/** Un fait à mettre en scène. Le serveur décide ; le navigateur ne fait que montrer. */
export interface GameEvent {
  type: string
  actor: CharacterId | 'axiome' | 'archivist' | null
  target: CharacterId | null
  text: Text | string | null // phrase à lire, ou nom d'une scène
  data: Record<string, unknown>
}

export const FIRST_NAME: Record<CharacterId, string> = {
  victor: 'Victor', lena: 'Lena', adrian: 'Adrian', emma: 'Emma',
}

/** Retourne le personnage à l'origine d'un événement, ou null pour une voix de la tour. */
export const personOf = (event: GameEvent): CharacterId | null =>
  event.actor === 'axiome' || event.actor === 'archivist' ? null : event.actor

/** Profil public affiché à l'écran de choix. */
export interface Profile {
  id: CharacterId
  name: Text
  role: Text
  pitch: Text
  power: Text
}
