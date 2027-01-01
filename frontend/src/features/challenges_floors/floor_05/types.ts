/** Réponses du serveur propres à l'étage 5 (`floor_05/projection.py`). */

import type { Text } from '../shared/language'
import type { BaseCharacter, BaseView, CharacterId } from '../shared/types'

export * from '../shared/types'
export type Zone = 'A' | 'B'
export type ConsoleId = 'console_a' | 'console_b'

export interface CharacterView extends BaseCharacter {
  zone: Zone | null
  integrity: number
}

export interface ConsoleView { id: ConsoleId; zone: Zone; lit_turn: number | null }

export interface ReceivedCode {
  code: string
  console: ConsoleId
  sender: CharacterId
  turn: number
  status: 'untested' | 'refused' | 'accepted'
}

export interface Summary {
  title: Text
  facts: Text[]
  success: boolean
  game_over: boolean
  integrity: Partial<Record<CharacterId, { before: number; after: number }>>
  eliminated: CharacterId[]
}

export interface FloorFiveView extends BaseView {
  floor: 5
  phase: 'play' | 'finished'
  window: number
  solo: boolean
  zone: Zone | null
  characters: CharacterView[]
  consoles: ConsoleView[]
  clues: { console: ConsoleId; code: string }[]
  received: ReceivedCode[]
  sent: { turn: number; code: string; truthful: boolean }[]
  summary: Summary | null
}
