/** Projection F08 : textes autorisés reçus du serveur, aucun contenu embarqué. */

import type { Text } from '../shared/language'
import type { BaseCharacter, BaseView, CharacterId } from '../shared/types'

export * from '../shared/types'

export interface DossierView {
  owner: CharacterId
  title: Text
  paragraphs: Text[]
  public: boolean
}

export interface FloorEightView extends BaseView {
  floor: 8
  phase: 'play' | 'finished'
  solo: boolean
  characters: Array<BaseCharacter & { integrity: number }>
  stations: Array<{ id: string; owner: CharacterId; activated: boolean; fragment: Text | null }>
  required_activations: number
  files: DossierView[]
  grants: Array<{ owner: CharacterId; grantee: CharacterId }>
  credits: number
  summary: {
    title: Text
    success: boolean
    game_over: boolean
    integrity: Partial<Record<CharacterId, { before: number; after: number }>>
    eliminated: CharacterId[]
  } | null
}
