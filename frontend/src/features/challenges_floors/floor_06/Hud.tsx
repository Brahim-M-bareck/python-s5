/** Bandeau et carte du joueur de l'étage 6 : stock, fonds commun, protections et jetons. */

import { useSay, type Sayable } from '../shared/language'
import { Portrait } from '../shared/Portrait'
import { Notes } from '../shared/RoomFrame'
import { ChallengePanel } from '../shared/TopPanels'
import type { Note } from '../shared/useRoom'
import { FIRST_NAME, type CharacterView, type FloorSixView } from './types'

const IMPRESSION = { ALLY: 'Confiance', NEUTRAL: 'Neutre', WARY: 'Méfiance', HOSTILE: 'Hostilité' } as const

/** Bandeau du haut : défi, tours, règle, stock et fonds, autres survivants. */
export function TopBar({ view, notes }: { view: FloorSixView; notes: Note[] }) {
  const say = useSay()
  const { fund } = view
  return (
    <div className="top">
      <div className="left">
        <ChallengePanel title="La Pénurie" rule={view.rule} stakes={view.stakes}
          turn={view.phase === 'play' ? view.turn : null} maxTurns={view.max_turns}>
          <p className="lock">
            <span className={view.stock > 0 ? 'lamp lit' : 'lamp'}>
              {say('Distributeur : {count}', { count: view.stock })}{' '}
            </span>
            <span className={fund.funded > 0 ? 'lamp lit' : 'lamp'}>
              {say(fund.funded > 0 ? 'Fonds : unité payée' : 'Fonds : {amount} sur {price}',
                { amount: fund.amount, price: fund.price })}
            </span>
          </p>
        </ChallengePanel>
        <Notes notes={notes} />
      </div>
      <ul className="others">
        {view.characters.filter((c) => c.id !== view.player).map((c) => <Other key={c.id} c={c} />)}
      </ul>
    </div>
  )
}

function Other({ c }: { c: CharacterView }) {
  const say = useSay()
  const who = FIRST_NAME[c.id]
  return (
    <li className={c.eliminated ? 'gone' : ''}>
      <Portrait who={c.id} mood={c.impression === 'HOSTILE' ? 'angry' : 'neutral'} />
      <div>
        <strong>{say(who)}</strong>
        {c.eliminated
          ? <span className="fate">{say('[who:Éliminé|Éliminée]', { who })}</span>
          : <span className="promise">
            {say(c.protected ? '[who:Protégé|Protégée] · intégrité {integrity}' : 'Sans protection · intégrité {integrity}',
              { who, integrity: c.integrity })}
          </span>}
        {c.impression && !c.eliminated && <span className={`impression ${c.impression}`}>{say(IMPRESSION[c.impression])}</span>}
      </div>
    </li>
  )
}

/** Carte du joueur : sa protection et sa provenance, ses crédits, ses jetons, son attribution. */
export function PlayerCard({ view }: { view: FloorSixView }) {
  const say = useSay()
  const me = view.characters.find((c) => c.id === view.player)
  const you = FIRST_NAME[view.player]
  const mine = view.protections.find((p) => p.id === view.player)
  const lines: Sayable[] = []
  if (!mine) lines.push(say('Sans protection'))
  else if (mine.by === view.player) lines.push(say('[you:Protégé|Protégée] par vous-même', { you }))
  else lines.push(say('[you:Protégé|Protégée] par {name}', { you, name: FIRST_NAME[mine.by] }))
  lines.push(say('Crédits : {count}', { count: view.credits }))
  if (view.tokens > 0) lines.push(say('Jetons de protection : {count}', { count: view.tokens }))
  if (view.claimed) lines.push(say('Vous avez fait votre attribution.', { you }))
  return (
    <section className="me">
      <Portrait who={view.player} />
      <div>
        <strong>{say(you)}</strong>
        <ul>
          {me && <li>{say('Intégrité : {integrity}', { integrity: me.integrity })}</li>}
          {lines.map((text, index) => <li key={index}><bdi>{say(text)}</bdi></li>)}
        </ul>
      </div>
    </section>
  )
}
