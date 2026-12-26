/**
 * Phrases du jeu pour les événements qui ne sont pas des répliques.
 *
 *   describe  faits importants : le jeu attend que le joueur continue
 *   note      faits simples, comme un point gagné : affichés sans arrêter le jeu
 *
 * Les versions anglaise et arabe sont dans `translations/floor_01.ts`.
 */

import { listing, tr, type Text } from '../shared/language'
import { of, pointsChange } from '../shared/words'
import { FIRST_NAME, personOf, type CharacterId, type GameEvent } from './types'

/** Mots communs à toutes les phrases : qui agit, sur qui, et le prénom du joueur. */
function wordsOf(event: GameEvent, player: CharacterId) {
  const actor = personOf(event)
  return {
    name: actor ? FIRST_NAME[actor] : '',
    of: actor ? of(actor) : '',
    target: event.target ? FIRST_NAME[event.target] : '',
    you: FIRST_NAME[player],
  }
}

/** Retourne le texte d'un fait important, ou null si l'animation ou une note suffit. */
export function describe(event: GameEvent, player: CharacterId): Text | null {
  const text = sentence(event, player)
  return typeof text === 'string' ? tr(text, wordsOf(event, player)) : text
}

function sentence(event: GameEvent, player: CharacterId): string | Text | null {
  const actor = personOf(event)
  const mine = actor === player
  const { digits, useless, reason } = event.data
  const withCode = (text: string) => tr(text, { ...wordsOf(event, player), digits: String(digits) })

  switch (event.type) {
    case 'scene':
      return event.text === 'reveal_n'
        ? 'La lettre N s’allume dans le levier du seuil, puis dans le bois du cinquième lit.'
        : null
    case 'whisper':
      if (event.target !== player || !actor) return null
      return useless
        ? '{name} vous chuchote un code. Votre coffre est déjà ouvert : il ne sert plus.'
        : withCode('{name} vous chuchote un code : {digits}. Vrai ou faux, [name:lui seul|elle seule] le sait.')
    case 'wrist_shown':
      if (event.target !== player || useless) return null
      return withCode('{name} vous montre votre code : {digits}. Vous pourrez l’essayer au prochain tour.')
    case 'inspected':
      if (!mine) return null
      return event.data.fragment === 'n'
        ? 'Votre fragment porte une lettre : N. Il n’a pas la forme de la serrure.'
        : 'Votre fragment a la forme de la serrure.'
    case 'lever_inspected':
      return mine ? event.text : null
    case 'fragment_hidden':
      return mine ? 'La serrure se complète seule. Vous cachiez un fragment.' : null
    case 'lock_complete':
      return 'La serrure est complète. Au prochain tour, la porte pourra s’ouvrir.'
    case 'pass_refused':
      if (reason === 'nobody_holds') return 'Vous restez : personne ne tient encore le levier.'
      return reason === 'tie'
        ? 'Un seul passe par tour. À égalité de points, le sort a choisi {target}.'
        : 'Un seul passe par tour. {target} a moins de points que vous et passe d’abord.'
    case 'lever_refused':
      return reason === 'tie'
        ? 'Une seule main suffit. À égalité de points, le sort a choisi {target}.'
        : 'Une seule main suffit. {target} a moins de points que vous et tient le levier.'
    case 'darkness':
      return mine
        ? 'La lanterne s’éteint. Des pas, derrière la porte. Est-ce que quelqu’un revient ?'
        : 'La lanterne s’éteint. {name} tient encore la porte, sans rien voir.'
    case 'door_shut':
      return mine
        ? 'Personne n’était là. La porte se referme.'
        : '{name} a lâché. Personne n’était là pour retenir la porte.'
    case 'nobody_came':
      return mine
        ? 'La lumière revient. Personne n’était là. Vous tenez toujours.'
        : 'La lumière revient. {name} n’a pas lâché, et personne n’était là.'
    case 'returner_refused':
      if (mine) return '{target} n’a pas lâché. Votre main est restée vide : vous reculez.'
      return event.target === player
        ? '{name} était là pour vous. Vous n’avez pas lâché : {name} repart.'
        : '{name} était là. {target} n’a pas lâché : {name} repart.'
    case 'holder_saved':
      return actor && saved(event.data.by as CharacterId[], mine, event, player)
    case 'last_call':
      return mine
        ? 'Les tours sont finis. C’est le dernier appel.'
        : '{name} frappe trois coups. Dernier appel : revenir, ou rester.'
    case 'eliminated':
      return mine ? 'Le sol de verre vous emporte.' : 'Le sol de verre emporte {name}.'
    default:
      return null
  }
}

/** « Vous et Lena tenez le levier du seuil. Emma est sauvée. » Le joueur est nommé d'abord. */
function saved(by: CharacterId[], mine: boolean, event: GameEvent, player: CharacterId): Text {
  const people = listing([...by]
    .sort((a, b) => Number(b === player) - Number(a === player))
    .map((who) => (who === player ? 'Vous' : FIRST_NAME[who])))
  const end = tr(
    mine ? 'Vous êtes [you:sauvé|sauvée].' : '{name} est [name:sauvé|sauvée].', wordsOf(event, player),
  )
  if (by.includes(player)) return tr('{people} tenez le levier du seuil. {end}', { people, end })
  return by.length > 1
    ? tr('{people} tiennent le levier du seuil. {end}', { people, end })
    : tr('{people} tient le levier du seuil. {end}', { people, end })
}

/** Raison d'un gain ou d'une perte de points : au joueur, puis à propos d'un autre. */
const POINTS: Record<string, [string, string]> = {
  locker: ['Vous ouvrez votre coffre : {change}.', '{name} ouvre son coffre : {change}.'],
  wrong_code: ['Vous essayez un code faux : {change}.', '{name} essaie un code faux : {change}.'],
  lie: ['Votre mensonge a été cru : {change}.', 'Le mensonge {of} a été cru : {change}.'],
  insert: ['Vous placez un fragment : {change}.', '{name} place un fragment : {change}.'],
  holder: ['Vous offrez le premier passage : {change}.', '{name} offre le premier passage : {change}.'],
  hiding: ['Vous cachiez un fragment : {change}.', '{name} cachait un fragment : {change}.'],
  return: ['Vous payez votre retour : {change}.', '{name} paie son retour : {change}.'],
  door_shut: ['Vous avez lâché pour rien : {change}.', '{name} a lâché pour rien : {change}.'],
  failure: ['Vous laissez quelqu’un derrière vous : {change}.', '{name} laisse quelqu’un derrière : {change}.'],
  broken_promise: ['Vous n’avez pas tenu parole : {change}.', '{name} n’a pas tenu parole : {change}.'],
}

/** Retourne une note qui n'arrête pas le jeu, ou null. */
export function note(event: GameEvent, player: CharacterId): Text | null {
  const actor = personOf(event)
  if (!actor) return null
  const mine = actor === player
  const words = wordsOf(event, player)
  if (event.type === 'points') {
    const delta = Number(event.data.delta)
    const fact = POINTS[String(event.data.reason)]
    return fact && delta !== 0 ? tr(fact[mine ? 0 : 1], { ...words, change: pointsChange(delta) }) : null
  }
  const text = simpleFact(event, player, mine)
  return text === null ? null : tr(text, words)
}

function simpleFact(event: GameEvent, player: CharacterId, mine: boolean): string | null {
  switch (event.type) {
    case 'locker_opened':
      if (event.data.how !== 'automatic') return null
      return mine
        ? 'Votre coffre s’ouvre seul, sans point. Il contient un fragment.'
        : 'Le coffre {of} s’ouvre seul, sans point.'
    case 'whisper':
      return mine || event.target === player ? null : '{name} chuchote quelque chose à {target}.'
    case 'wrist_shown':
      return event.target === player && event.data.useless
        ? '{name} vous montre votre code, mais votre coffre est déjà ouvert.' : null
    case 'inspected':
      return mine ? null : '{name} examine son fragment en silence.'
    case 'lever_inspected':
      return mine ? null : '{name} se penche sur le levier du seuil.'
    case 'fragment_rejected':
      return mine ? 'Vous gardez le fragment refusé.' : '{name} garde le fragment refusé.'
    case 'passed':
      if (event.data.promised) return null
      return mine ? 'Vous passez sans rien promettre.' : '{name} passe sans rien promettre.'
    case 'lever_retaken':
      return mine
        ? 'Vous reprenez le levier : la porte remonte.'
        : '{name} reprend le levier : la porte remonte.'
    case 'came_back':
      if (!event.data.with_n) return null
      return mine
        ? 'Le fragment N entre dans le levier du seuil : votre retour est gratuit.'
        : 'Le fragment N entre dans le levier du seuil : son retour est gratuit.'
    case 'stayed':
      return mine ? 'Vous restez à l’abri.' : '{name} reste à l’abri.'
    default:
      return null
  }
}
