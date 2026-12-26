/** Contrat avec le serveur : ces types décrivent exactement les réponses de l'API. */

import type { BaseCharacter, BaseView, CharacterId, Impression } from '../shared/types'

export * from '../shared/types'
export type Phase = 'wrist' | 'door' | 'dark' | 'last_call' | 'reveal' | 'finished'
export interface CharacterView extends BaseCharacter {
  locker_open: boolean
  inside: boolean
  promised: boolean | null
}

export interface Summary {
  success: boolean
  game_over: boolean
  eliminated: CharacterId | null
  title: string
  facts: string[] // ce qui a compté : retours, refus, mensonges prouvés
  points: Record<CharacterId, {
    before: number
    after: number
    changes: { delta: number; reason: string }[]
  }>
  impressions: Partial<Record<CharacterId, Impression>>
  promises_kept: CharacterId[]
  promises_broken: CharacterId[]
  memory: string
  decisions: string[]
}

export interface FloorOneView extends BaseView {
  floor: 1
  phase: Phase
  characters: CharacterView[]
  bracelet: { target: CharacterId; digits: string }
  received_code: { digits: string; giver: CharacterId; public: boolean } | null
  fragment: 'true' | 'n' | 'unknown' | null
  personal_object: string | null
  lever_known: boolean
  inserted: number
  door_ready: boolean
  door_open: boolean
  holder: CharacterId | null
  threshold_held: boolean // quelqu'un tient le levier du seuil
  letter_lit: boolean // la lettre N a été révélée
  summary: Summary | null
}
