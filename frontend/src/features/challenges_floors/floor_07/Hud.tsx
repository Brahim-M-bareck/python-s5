/** Le serveur fournit les preuves visibles ; aucun compte global n'est dérivé ici. */

import { useSay } from '../shared/language'
import { Portrait } from '../shared/Portrait'
import { Notes } from '../shared/RoomFrame'
import { ChallengePanel } from '../shared/TopPanels'
import type { Note } from '../shared/useRoom'
import { FIRST_NAME, type FloorSevenView } from './types'

const IMPRESSION = { ALLY: 'Confiance', NEUTRAL: 'Neutre', WARY: 'Méfiance', HOSTILE: 'Hostilité' } as const

export function TopBar({ view, notes }: { view: FloorSevenView; notes: Note[] }) {
  const say = useSay()
  return (
    <div className="top">
      <div className="left">
        <ChallengePanel title="Le Tribunal" rule={view.rule} stakes={view.stakes}
          turn={view.phase === 'play' ? view.turn : null} maxTurns={view.max_turns}>
          <p className="lock">{say(view.period === 'ballot' ? 'Scrutin secret' : 'Délibération')}</p>
          <details>
            <summary>{say('Preuves publiques : {count}', { count: view.public_evidence.length })}</summary>
            <ul>{view.public_evidence.map((e) => <li key={e.id}><bdi>{say(e.description)}</bdi></li>)}</ul>
          </details>
        </ChallengePanel>
        <Notes notes={notes} />
      </div>
      <ul className="others">
        {view.characters.filter((c) => c.id !== view.player).map((c) => (
          <li key={c.id} className={c.eliminated ? 'gone' : ''}>
            <Portrait who={c.id} mood={c.impression === 'HOSTILE' ? 'angry' : 'neutral'} />
            <div>
              <strong>{say(FIRST_NAME[c.id])}</strong>
              <span className="fate">{c.eliminated
                ? say('[who:Éliminé|Éliminée]', { who: FIRST_NAME[c.id] })
                : say('Intégrité : {integrity}', { integrity: c.integrity })}</span>
              {c.impression && !c.eliminated && <span className={`impression ${c.impression}`}>{say(IMPRESSION[c.impression])}</span>}
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}

export function PlayerCard({ view }: { view: FloorSevenView }) {
  const say = useSay()
  const me = view.characters.find((c) => c.id === view.player)
  return (
    <section className="me">
      <Portrait who={view.player} />
      <div>
        <strong>{say(FIRST_NAME[view.player])}</strong>
        <ul>
          {me && <li>{say('Intégrité : {integrity}', { integrity: me.integrity })}</li>}
          <li>{say('Crédits : {count}', { count: view.credits })}</li>
        </ul>
        <details>
          <summary>{say('Vos preuves non publiées')}</summary>
          <ul>{view.known_evidence.map((e) => <li key={e.id}><bdi>{say(e.description)}</bdi></li>)}</ul>
          {view.known_evidence.length === 0 && <p>{say('Aucune preuve privée à présenter.')}</p>}
        </details>
      </div>
    </section>
  )
}
