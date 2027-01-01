/** Projection autorisée du Tribunal : aucun bulletin ni décompte. */

import type { Text } from '../shared/language'
import type { BaseCharacter, BaseView, CharacterId } from '../shared/types'

export * from '../shared/types'

export interface CharacterView extends BaseCharacter { integrity: number }
export interface EvidenceView { id: string; description: Text }
export interface PublicEvidenceView extends EvidenceView { target_id: CharacterId }

export interface Summary {
  title: Text
  facts: Text[]
  convicted: CharacterId | null
  success: boolean
  game_over: boolean
  integrity: Partial<Record<CharacterId, { before: number; after: number }>>
  eliminated: CharacterId[]
}

export interface FloorSevenView extends BaseView {
  floor: 7
  phase: 'play' | 'finished'
  period: 'deliberation' | 'ballot'
  solo: boolean
  characters: CharacterView[]
  known_evidence: EvidenceView[]
  public_evidence: PublicEvidenceView[]
  credits: number
  summary: Summary | null
}
