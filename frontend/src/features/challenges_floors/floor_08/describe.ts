import type { Text } from '../shared/language'
import type { GameEvent } from './types'

const BLOCKING = new Set(['intro', 'station_activated', 'file_published', 'timeout', 'eliminated', 'doors_open'])
const NOTICES = new Set(['file_read', 'file_access_granted'])

export function describe(event: GameEvent): Text | null {
  return BLOCKING.has(event.type) && event.text && typeof event.text === 'object' ? event.text : null
}

export function note(event: GameEvent): Text | null {
  return NOTICES.has(event.type) && event.text && typeof event.text === 'object' ? event.text : null
}
