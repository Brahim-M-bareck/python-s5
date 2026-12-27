/** Réponses du serveur propres à l'étage 2. */

import type { Text } from '../shared/language'
import type { BaseView, CharacterId, Impression } from '../shared/types'

export * from '../shared/types'
export type Phase = 'file' | 'desk' | 'vote' | 'finished'

export interface CharacterView {
  id: CharacterId
  name: Text
  points: number
  eliminated: boolean
  gave_word: boolean
  has_my_word: boolean
  impression: Impression | null
}

export interface DocumentView {
  id: string
  title: Text
  status: 'desk' | 'proposed' | 'archived'
  depositor: CharacterId | null
  content: { text: Text; touches: CharacterId | null } | null
  claims: Partial<Record<CharacterId, boolean>>
}

export interface Summary {
  success: boolean
  game_over: boolean
  eliminated: CharacterId | null
  points: Partial<Record<CharacterId, {
    before: number
    after: number
    changes: { delta: number; reason: Text }[]
  }>>
  impressions: Partial<Record<CharacterId, Impression>>
  confessed: CharacterId[]
  word_broken: CharacterId[]
  forgery: { title: Text; depositor: CharacterId; signer: CharacterId | null } | null
  votes: Partial<Record<CharacterId, number>> | null // totaux seulement
  timed_out: boolean // échec faute de temps, sans faux archivé
  memory: Text
  decisions: Text[]
}

export interface FloorTwoView extends BaseView {
  floor: 2
  phase: Phase
  characters: CharacterView[]
  file: {
    subject: CharacterId
    opened: boolean
    fate: 'returned' | 'shredded' | 'kept' | null
    clue: { document: string; title: Text; is_true: boolean } | null
  }
  documents: DocumentView[]
  archived_count: number
  places: number // documents à archiver
  summary: Summary | null
}
