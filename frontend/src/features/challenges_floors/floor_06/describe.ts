/**
 * Phrases des événements de l'étage 6. Le serveur écrit déjà presque tout (FR/EN/AR) ;
 * la page n'ajoute que la perte d'intégrité.
 *
 *   describe  faits importants : le jeu attend que le joueur continue
 *   note      faits simples : affichés sans arrêter le jeu
 */

import { tr, type Text } from '../shared/language'
import { FIRST_NAME, personOf, type CharacterId, type GameEvent } from './types'

const BLOCKING = new Set([
  'intro', 'protected', 'unit_funded', 'protection_refused', 'fund_refused', 'all_protected', 'timeout', 'eliminated',
])

const serverText = (event: GameEvent): Text | null =>
  event.text && typeof event.text === 'object' ? event.text : null

export function describe(event: GameEvent): Text | null {
  return BLOCKING.has(event.type) ? serverText(event) : null
}

export function note(event: GameEvent, player: CharacterId): Text | null {
  if (event.type === 'fund_contribution') return serverText(event)
  const who = personOf(event)
  if (event.type === 'integrity_lost' && who) {
    const amount = Number(event.data.amount)
    return who === player
      ? tr('Vous perdez {amount} d’intégrité.', { amount, you: FIRST_NAME[player] })
      : tr('{name} perd {amount} d’intégrité.', { name: FIRST_NAME[who], amount })
  }
  return null
}
