/** Les textes autorisés arrivent du serveur dans les trois langues. */

import type { Text } from '../shared/language'
import type { GameEvent } from './types'

const BLOCKING = new Set(['intro', 'evidence_presented', 'verdict', 'eliminated', 'doors_open'])

export function describe(event: GameEvent): Text | null {
  return BLOCKING.has(event.type) && event.text && typeof event.text === 'object' ? event.text : null
}

export function note(): Text | null { return null }
