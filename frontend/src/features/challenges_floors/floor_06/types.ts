/** Réponses du serveur propres à l'étage 6 (`floor_06/projection.py`). */

import type { Text } from '../shared/language'
import type { BaseCharacter, BaseView, CharacterId } from '../shared/types'

export * from '../shared/types'
export type Source = 'stock' | 'extra' | 'token' | 'gift'

export interface CharacterView extends BaseCharacter {
  integrity: number
  protected: boolean
}

export interface ProtectionView { id: CharacterId; by: CharacterId; source: Source; turn: number }

export interface FundView {
  amount: number
  price: number
  funded: number
  max: number
  left: number
  contributions: { id: CharacterId; amount: number }[]
}

export interface Summary {
  title: Text
  facts: Text[]
  success: boolean
  game_over: boolean
  integrity: Partial<Record<CharacterId, { before: number; after: number }>>
  eliminated: CharacterId[]
}

export interface FloorSixView extends BaseView {
  floor: 6
  phase: 'play' | 'finished'
  solo: boolean
  characters: CharacterView[]
  stock: number
  fund: FundView
  protections: ProtectionView[]
  claimed: boolean
  tokens: number
  credits: number
  summary: Summary | null
}
