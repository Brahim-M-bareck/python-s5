/**
 * Phrases du jeu pour les événements de l'étage 2 qui ne sont pas des répliques.
 *
 *   describe  faits importants : le jeu attend que le joueur continue
 *   note      raison d'un point gagné ou perdu : affichée sans arrêter le jeu
 */

import { of } from '../shared/words'
import { FIRST_NAME, personOf, type CharacterId, type GameEvent } from './types'
import { typeset } from './typography'

/** Phrase à afficher pour cet événement, ou null s'il n'y a rien à lire. */
export function describe(event: GameEvent, player: CharacterId): string | null {
  const text = sentence(event, player)
  return text && typeset(text)
}

/** « un faux » est un nom : il convient à tous les documents, quel que soit leur genre. */
export const verdict = (isTrue: unknown) => (isTrue ? 'authentique' : 'un faux')

function sentence(event: GameEvent, player: CharacterId): string | null {
  const actor = personOf(event)
  const name = actor ? FIRST_NAME[actor] : ''
  const target = event.target ? FIRST_NAME[event.target] : ''
  const mine = actor === player
  const title = String(event.data.title)

  switch (event.type) {
    case 'thought':
    case 'caption': // but de l'étage, puis légende de la photographie
    case 'vote_opened': // le faux, ses responsables et les voix qu'ils portent déjà
      return event.text
    case 'empty_chair':
      return event.target ? `Une chaise restera vide : celle ${of(event.target)}.` : 'Une chaise restera vide.'
    case 'file_read':
      return mine
        ? `Le sceau cède. Une note dit : « ${title} : ${verdict(event.data.is_true)}. »`
        : `${name} brise le sceau ${event.target === player ? 'de votre dossier' : `du dossier ${of(event.target!)}`}.`
    case 'file_kept':
      return event.target === player ? `${name} garde votre dossier.` : null
    case 'file_returned':
      if (event.target !== player) return null
      return event.data.sealed
        ? `${name} vous rend votre dossier, scellé. Vous lui donnez votre parole : pas de vote contre ${pronoun(actor)}.`
        : `${name} vous rend votre dossier. Le sceau est brisé.`
    case 'file_shredded':
      if (event.target === player) {
        return `${name} a détruit votre dossier. Vous lui donnez votre parole : pas de vote contre ${pronoun(actor)}.`
      }
      return mine ? null : `Le broyeur gronde. ${name} vient de détruire le dossier ${of(event.target!)}.`
    case 'examined':
      if (!mine) return null
      return `${title}. ${String(event.data.text)}`
    case 'announced':
      return `${mine ? 'Vous déclarez' : `${name} déclare`} : « ${title} : ${verdict(event.data.as_true)}. »`
    case 'gesture':
      return mine ? `Sans le vouloir, votre corps vous trahit : ${FIRST_NAME[player]} ${event.text}` : `${name} ${event.text}`
    case 'deposited':
      return `${mine ? 'Vous déposez' : `${name} dépose`} : ${title}.`
    case 'withdrawn':
      return `${mine ? 'Vous retirez' : `${name} retire`} : ${title}.`
    case 'action_lost': // chacun ne lit que ses propres occasions manquées
      return mine ? `Trop tard : ${title}. ${String(event.data.reason)}` : null
    case 'claim_disproved':
      return mine
        ? 'L’archiviste vient de vous contredire. Les autres vous croiront moins.'
        : `L’archiviste vient de contredire ${name}. Sa parole vaut moins qu’avant.`
    case 'archived': { // le verdict d'un faux est dit par l'archiviste, juste après
      const signed = actor ? `${mine ? 'Vous signez' : `${name} signe`} : ` : ''
      const approved = event.data.is_true ? ' L’archiviste : « Authentique. »' : ''
      return `${signed}${title}.${approved} ${String(event.data.text)}`
    }
    case 'floor_solved':
      return 'Trois vérités sont archivées. La sortie s’ouvre.'
    case 'shadow_box':
      return 'Le dernier document tombe dans une boîte marquée 7. Personne ne l’a choisi.'
    case 'votes_counted':
      return `Les voix sont comptées. ${tally(event.data.votes as Votes, player)}`
    case 'eliminated':
      return mine ? 'Le sol de verre vous emporte.' : `Le sol de verre emporte ${name}.`
    case 'word_broken':
      return mine
        ? `Tout le monde le sait : vous aviez donné votre parole à ${target}.`
        : `${name} ${event.target === player ? 'vous avait donné sa parole' : `avait donné sa parole à ${target}`}. Parole rompue.`
    default:
      return null
  }
}

type Votes = Partial<Record<CharacterId, number>>

/** Totaux du vote : « Victor : 3 voix. Vous : 1 voix. » Jamais qui a voté pour qui. */
export const tally = (votes: Votes, player: CharacterId): string =>
  (Object.entries(votes) as [CharacterId, number][])
    .filter(([, count]) => count > 0)
    .sort(([, a], [, b]) => b - a)
    .map(([who, count]) => `${who === player ? 'Vous' : FIRST_NAME[who]} : ${count} voix.`)
    .join(' ')

/** Retourne une note qui n'arrête pas le jeu : la raison d'un gain ou d'une perte. */
export function note(event: GameEvent, player: CharacterId): string | null {
  const who = personOf(event)
  const delta = Number(event.data.delta)
  if (event.type !== 'points' || !who || delta === 0) return null
  const verb = (you: string, other: string) => (who === player ? `Vous ${you}` : `${FIRST_NAME[who]} ${other}`)
  const facts: Record<string, string> = {
    deposit: verb('avez déposé une vérité', 'a déposé une vérité'),
    sign: verb('avez signé une vérité', 'a signé une vérité'),
    exposed: who === player ? 'Votre secret est révélé' : `Le secret ${of(who)} est révélé`,
    word: verb('avez rompu votre parole', 'a rompu sa parole'),
    failure: verb('payez cet échec', 'paie cet échec'),
  }
  const fact = facts[String(event.data.reason)]
  const amount = Math.abs(delta)
  return fact ? typeset(`${fact} : ${delta > 0 ? '+' : '−'}${amount} point${amount > 1 ? 's' : ''}.`) : null
}

const pronoun = (who: CharacterId | null) => (who === 'lena' || who === 'emma' ? 'elle' : 'lui')
