/** Mots partagés par plusieurs écrans. */

import { FIRST_NAME, type CharacterId, type GameEvent, type Impression } from './types'

/** « de Victor », mais « d’Emma ». */
export const of = (who: CharacterId) => (/^[AEIOU]/.test(FIRST_NAME[who]) ? 'd’' : 'de ') + FIRST_NAME[who]

/** Nom affiché au-dessus d'une réplique, ou null pour le récit. */
export function speakerName(speaker: GameEvent['actor']): string | null {
  if (speaker === null) return null
  if (speaker === 'axiome') return 'AXIOME'
  return speaker === 'archivist' ? 'L’ARCHIVISTE' : FIRST_NAME[speaker]
}

export const IMPRESSION_OF_YOU: Record<Impression, string> = {
  ALLY: 'vous fait confiance', NEUTRAL: 'reste neutre',
  WARY: 'se méfie de vous', HOSTILE: 'vous en veut',
}
