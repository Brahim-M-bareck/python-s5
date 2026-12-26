/**
 * Phrases du jeu pour les événements de l'étage 2 qui ne sont pas des répliques.
 *
 *   describe  faits importants : le jeu attend que le joueur continue
 *   note      raison d'un point gagné ou perdu : affichée sans arrêter le jeu
 *
 * Les versions anglaise et arabe sont dans `translations/floor_02.ts`.
 */

import { together, tr, type Params, type Sayable, type Text } from '../shared/language'
import { of, pointsChange } from '../shared/words'
import { FIRST_NAME, personOf, type CharacterId, type GameEvent } from './types'

/** « un faux » est un nom : il convient à tous les documents, quel que soit leur genre. */
export const verdict = (isTrue: unknown) => (isTrue ? 'authentique' : 'un faux')

/** Phrase à afficher pour cet événement, ou null s'il n'y a rien à lire. */
export function describe(event: GameEvent, player: CharacterId): Text | null {
  const text = sentence(event, player)
  return text === null ? null : tr(text, wordsOf(event, player))
}

/** Mots communs à toutes les phrases. « {of} » désigne la personne visée : « de Victor ». */
function wordsOf(event: GameEvent, player: CharacterId): Params {
  const actor = personOf(event)
  const { data, target } = event
  return {
    name: actor ? FIRST_NAME[actor] : '',
    target: target ? FIRST_NAME[target] : '',
    of: target ? of(target) : '',
    you: FIRST_NAME[player],
    title: data.title as Sayable,
    text: (data.text ?? event.text ?? '') as Sayable,
    verdict: verdict(event.type === 'announced' ? data.as_true : data.is_true),
  }
}

function sentence(event: GameEvent, player: CharacterId): Sayable | null {
  const actor = personOf(event)
  const mine = actor === player
  const aboutYou = event.target === player

  switch (event.type) {
    case 'thought':
    case 'caption': // but de l'étage, puis légende de la photographie
    case 'vote_opened': // le faux, ses responsables et les voix qu'ils portent déjà
      return event.text
    case 'empty_chair':
      return event.target ? 'Une chaise restera vide : celle {of}.' : 'Une chaise restera vide.'
    case 'file_read':
      if (mine) return 'Le sceau cède. Une note dit : « {title} : {verdict}. »'
      return aboutYou ? '{name} brise le sceau de votre dossier.' : '{name} brise le sceau du dossier {of}.'
    case 'file_kept':
      return aboutYou ? '{name} garde votre dossier.' : null
    case 'file_returned':
      if (!aboutYou) return null
      return event.data.sealed
        ? '{name} vous rend votre dossier, scellé. Vous lui donnez votre parole : pas de vote contre [name:lui|elle].'
        : '{name} vous rend votre dossier. Le sceau est brisé.'
    case 'file_shredded':
      if (aboutYou) {
        return '{name} a détruit votre dossier. Vous lui donnez votre parole : pas de vote contre [name:lui|elle].'
      }
      return mine ? null : 'Le broyeur gronde. {name} vient de détruire le dossier {of}.'
    case 'examined':
      return mine ? '{title}. {text}' : null
    case 'announced':
      return mine ? 'Vous déclarez : « {title} : {verdict}. »' : '{name} déclare : « {title} : {verdict}. »'
    case 'gesture':
      return mine ? 'Sans le vouloir, votre corps vous trahit : {name} {text}' : '{name} {text}'
    case 'deposited':
      return mine ? 'Vous déposez : {title}.' : '{name} dépose : {title}.'
    case 'withdrawn':
      return mine ? 'Vous retirez : {title}.' : '{name} retire : {title}.'
    case 'action_lost': // chacun ne lit que ses propres occasions manquées
      if (!mine) return null
      return tr('Trop tard : {title}. {reason}', {
        title: event.data.title as Sayable, reason: event.data.reason as Sayable,
      })
    case 'claim_disproved':
      return mine
        ? 'L’archiviste vient de vous contredire. Les autres vous croiront moins.'
        : 'L’archiviste vient de contredire {name}. Sa parole vaut moins qu’avant.'
    case 'archived': { // le verdict d'un faux est dit par l'archiviste, juste après
      const words = wordsOf(event, player)
      const rest = tr(event.data.is_true ? '{title}. L’archiviste : « Authentique. » {text}' : '{title}. {text}', words)
      if (!actor) return rest
      return tr(mine ? 'Vous signez : {rest}' : '{name} signe : {rest}', { ...words, rest })
    }
    case 'floor_solved':
      return 'Trois vérités sont archivées. La sortie s’ouvre.'
    case 'shadow_box':
      return 'Le dernier document tombe dans une boîte marquée 7. Personne ne l’a choisi.'
    case 'votes_counted':
      return tr('Les voix sont comptées. {tally}', { tally: tally(event.data.votes as Votes, player) })
    case 'eliminated':
      return mine ? 'Le sol de verre vous emporte.' : 'Le sol de verre emporte {name}.'
    case 'word_broken':
      if (mine) return 'Tout le monde le sait : vous aviez donné votre parole à {target}.'
      return aboutYou
        ? '{name} vous avait donné sa parole. Parole rompue.'
        : '{name} avait donné sa parole à {target}. Parole rompue.'
    default:
      return null
  }
}

type Votes = Partial<Record<CharacterId, number>>

/** Totaux du vote : « Victor : 3 voix. Vous : 1 voix. » Jamais qui a voté pour qui. */
export const tally = (votes: Votes, player: CharacterId): Text =>
  together((Object.entries(votes) as [CharacterId, number][])
    .filter(([, count]) => count > 0)
    .sort(([, a], [, b]) => b - a)
    .map(([who, count]) => tr('{who} : {count} voix.', { who: who === player ? 'Vous' : FIRST_NAME[who], count })))

/** Raison d'un gain ou d'une perte de points : au joueur, puis à propos d'un autre. */
const POINTS: Record<string, [string, string]> = {
  deposit: ['Vous avez déposé une vérité : {change}.', '{name} a déposé une vérité : {change}.'],
  sign: ['Vous avez signé une vérité : {change}.', '{name} a signé une vérité : {change}.'],
  exposed: ['Votre secret est révélé : {change}.', 'Le secret {of} est révélé : {change}.'],
  word: ['Vous avez rompu votre parole : {change}.', '{name} a rompu sa parole : {change}.'],
  failure: ['Vous payez cet échec : {change}.', '{name} paie cet échec : {change}.'],
}

/** Retourne une note qui n'arrête pas le jeu : la raison d'un gain ou d'une perte. */
export function note(event: GameEvent, player: CharacterId): Text | null {
  const who = personOf(event)
  const delta = Number(event.data.delta)
  if (event.type !== 'points' || !who || delta === 0) return null
  const fact = POINTS[String(event.data.reason)]
  if (!fact) return null
  return tr(fact[who === player ? 0 : 1], { name: FIRST_NAME[who], of: of(who), change: pointsChange(delta) })
}
