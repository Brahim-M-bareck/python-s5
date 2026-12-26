/**
 * Phrases du jeu pour les événements qui ne sont pas des répliques.
 *
 *   describe  faits importants : le jeu attend que le joueur continue
 *   note      faits simples, comme un point gagné : affichés sans arrêter le jeu
 */

import { FIRST_NAME, personOf, type CharacterId, type GameEvent } from './types'
import { of } from '../shared/words'

const isWoman = (who: CharacterId) => who === 'lena' || who === 'emma'
/** Accorde un participe : « sauvé » ou « sauvée ». */
const agree = (who: CharacterId, word: string) => (isWoman(who) ? `${word}e` : word)
const amount = (points: number) => `${points} point${points > 1 ? 's' : ''}`

/** Écrit « Emma », « Emma et Lena » ou « Vous et Lena ». */
function listing(people: CharacterId[], player: CharacterId): string {
  const names = [...people]
    .sort((a, b) => Number(b === player) - Number(a === player))
    .map((who) => (who === player ? 'Vous' : FIRST_NAME[who]))
  return names.length > 1 ? `${names.slice(0, -1).join(', ')} et ${names.at(-1)}` : names[0] ?? ''
}

/** Retourne le texte d'un fait important, ou null si l'animation ou une note suffit. */
export function describe(event: GameEvent, player: CharacterId): string | null {
  const actor = personOf(event)
  const name = actor ? FIRST_NAME[actor] : ''
  const target = event.target ? FIRST_NAME[event.target] : ''
  const mine = actor === player
  const { digits, useless, reason } = event.data

  switch (event.type) {
    case 'scene':
      return event.text === 'reveal_n'
        ? 'La lettre N s’allume dans le levier du seuil, puis dans le bois du cinquième lit.'
        : null
    case 'whisper':
      if (event.target !== player || !actor) return null
      if (useless) return `${name} vous chuchote un code. Votre coffre est déjà ouvert : il ne sert plus.`
      return `${name} vous chuchote un code : ${String(digits)}. Vrai ou faux, ${isWoman(actor) ? 'elle seule' : 'lui seul'} le sait.`
    case 'wrist_shown':
      if (event.target !== player || useless) return null
      return `${name} vous montre votre code : ${String(digits)}. Vous pourrez l’essayer au prochain tour.`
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
        ? `Un seul passe par tour. À égalité de points, le sort a choisi ${target}.`
        : `Un seul passe par tour. ${target} a moins de points que vous et passe d’abord.`
    case 'lever_refused':
      return reason === 'tie'
        ? `Une seule main suffit. À égalité de points, le sort a choisi ${target}.`
        : `Une seule main suffit. ${target} a moins de points que vous et tient le levier.`
    case 'darkness':
      return mine
        ? 'La lanterne s’éteint. Des pas, derrière la porte. Est-ce que quelqu’un revient ?'
        : `La lanterne s’éteint. ${name} tient encore la porte, sans rien voir.`
    case 'door_shut':
      return mine
        ? 'Personne n’était là. La porte se referme.'
        : `${name} a lâché. Personne n’était là pour retenir la porte.`
    case 'nobody_came':
      return mine
        ? 'La lumière revient. Personne n’était là. Vous tenez toujours.'
        : `La lumière revient. ${name} n’a pas lâché, et personne n’était là.`
    case 'returner_refused':
      return mine
        ? `${target} n’a pas lâché. Votre main est restée vide : vous reculez.`
        : event.target === player
          ? `${name} était là pour vous. Vous n’avez pas lâché : ${name} repart.`
          : `${name} était là. ${target} n’a pas lâché : ${name} repart.`
    case 'holder_saved': {
      if (!actor) return null
      const by = event.data.by as CharacterId[]
      const verb = by.includes(player) ? 'tenez' : by.length > 1 ? 'tiennent' : 'tient'
      const end = mine ? `Vous êtes ${agree(actor, 'sauvé')}.` : `${name} est ${agree(actor, 'sauvé')}.`
      return `${listing(by, player)} ${verb} le levier du seuil. ${end}`
    }
    case 'last_call':
      return mine
        ? 'Les tours sont finis. C’est le dernier appel.'
        : `${name} frappe trois coups. Dernier appel : revenir, ou rester.`
    case 'eliminated':
      return mine ? 'Le sol de verre vous emporte.' : `Le sol de verre emporte ${name}.`
    default:
      return null
  }
}

/** Raison d'un gain ou d'une perte de points, en une phrase. */
function pointsNote(who: CharacterId, delta: number, reason: string, player: CharacterId): string | null {
  if (delta === 0) return null
  const mine = who === player
  const name = mine ? 'Vous' : FIRST_NAME[who]
  const change = `${delta > 0 ? '+' : '−'}${amount(Math.abs(delta))}`
  const verb = (you: string, other: string) => `${name} ${mine ? you : other}`
  const facts: Record<string, string> = {
    locker: verb('ouvrez votre coffre', 'ouvre son coffre'),
    wrong_code: verb('essayez un code faux', 'essaie un code faux'),
    lie: mine ? 'Votre mensonge a été cru' : `Le mensonge ${of(who)} a été cru`,
    insert: verb('placez un fragment', 'place un fragment'),
    holder: verb('offrez le premier passage', 'offre le premier passage'),
    hiding: verb('cachiez un fragment', 'cachait un fragment'),
    return: verb('payez votre retour', 'paie son retour'),
    door_shut: verb('avez lâché pour rien', 'a lâché pour rien'),
    failure: verb('laissez quelqu’un derrière vous', 'laisse quelqu’un derrière'),
    broken_promise: verb('n’avez pas tenu parole', 'n’a pas tenu parole'),
  }
  return facts[reason] ? `${facts[reason]} : ${change}.` : null
}

/** Retourne une note qui n'arrête pas le jeu, ou null. */
export function note(event: GameEvent, player: CharacterId): string | null {
  const actor = personOf(event)
  if (!actor) return null
  const mine = actor === player
  const name = mine ? 'Vous' : FIRST_NAME[actor]
  const target = event.target ? FIRST_NAME[event.target] : ''
  const verb = (you: string, other: string) => `${name} ${mine ? you : other}`

  switch (event.type) {
    case 'points':
      return pointsNote(actor, Number(event.data.delta), String(event.data.reason), player)
    case 'locker_opened':
      if (event.data.how !== 'automatic') return null
      return mine
        ? 'Votre coffre s’ouvre seul, sans point. Il contient un fragment.'
        : `Le coffre ${of(actor)} s’ouvre seul, sans point.`
    case 'whisper':
      return mine || event.target === player ? null : `${name} chuchote quelque chose à ${target}.`
    case 'wrist_shown':
      return event.target === player && event.data.useless
        ? `${name} vous montre votre code, mais votre coffre est déjà ouvert.` : null
    case 'inspected':
      return mine ? null : `${name} examine son fragment en silence.`
    case 'lever_inspected':
      return mine ? null : `${name} se penche sur le levier du seuil.`
    case 'fragment_rejected':
      return verb('gardez le fragment refusé', 'garde le fragment refusé') + '.'
    case 'passed':
      return event.data.promised ? null : `${verb('passez', 'passe')} sans rien promettre.`
    case 'lever_retaken':
      return `${verb('reprenez', 'reprend')} le levier : la porte remonte.`
    case 'came_back':
      return event.data.with_n
        ? `Le fragment N entre dans le levier du seuil : ${mine ? 'votre' : 'son'} retour est gratuit.` : null
    case 'stayed':
      return `${verb('restez', 'reste')} à l’abri.`
    default:
      return null
  }
}
