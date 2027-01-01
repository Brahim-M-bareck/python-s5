/** Bandeau et carte du joueur de l'étage 5 : zones, lampes des consoles, codes lus et reçus. */

import { useSay, type Sayable } from '../shared/language'
import { Portrait } from '../shared/Portrait'
import { Notes } from '../shared/RoomFrame'
import { ChallengePanel } from '../shared/TopPanels'
import type { Note } from '../shared/useRoom'
import { FIRST_NAME, type CharacterView, type FloorFiveView, type ReceivedCode } from './types'

const IMPRESSION = { ALLY: 'Confiance', NEUTRAL: 'Neutre', WARY: 'Méfiance', HOSTILE: 'Hostilité' } as const
const LETTER = { console_a: 'A', console_b: 'B' } as const
const STATUS: Record<ReceivedCode['status'], string> = {
  untested: 'pas encore essayé', refused: 'refusé', accepted: 'accepté',
}

/** Bandeau du haut : défi, tours, règle, lampes de la sortie et autres survivants. */
export function TopBar({ view, notes }: { view: FloorFiveView; notes: Note[] }) {
  const say = useSay()
  return (
    <div className="top">
      <div className="left">
        <ChallengePanel title="Le Labyrinthe" rule={view.rule} stakes={view.stakes}
          turn={view.phase === 'play' ? view.turn : null} maxTurns={view.max_turns}>
          <p className="lock">
            {view.consoles.map((c) => (
              <span key={c.id} className={c.lit_turn === null ? 'lamp' : 'lamp lit'}>
                {say(c.lit_turn === null ? 'Console {letter} : éteinte' : 'Console {letter} : tour {turn}',
                  { letter: LETTER[c.id], turn: c.lit_turn ?? 0 })}{' '}
              </span>
            ))}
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
          : <span className="promise">{say('Zone {zone} · intégrité {integrity}', { zone: c.zone ?? '', integrity: c.integrity })}</span>}
        {c.impression && !c.eliminated && <span className={`impression ${c.impression}`}>{say(IMPRESSION[c.impression])}</span>}
      </div>
    </li>
  )
}

/** Carte du joueur : sa zone, l'indice qu'il a lu, les codes reçus et ceux qu'il a transmis. */
export function PlayerCard({ view }: { view: FloorFiveView }) {
  const say = useSay()
  const me = view.characters.find((c) => c.id === view.player)
  const lines: Sayable[] = []
  for (const clue of view.clues) {
    lines.push(say('Indice lu : « {code} », console {letter}', { code: clue.code, letter: LETTER[clue.console] }))
  }
  for (const r of view.received) {
    lines.push(say('{name} : « {code} » ({status})', { name: FIRST_NAME[r.sender], code: r.code, status: STATUS[r.status] }))
  }
  for (const s of view.sent) {
    lines.push(say(s.truthful ? 'Transmis au tour {turn} : « {code} »' : 'Transmis au tour {turn} : « {code} » (faux)',
      { turn: s.turn, code: s.code }))
  }
  return (
    <section className="me">
      <Portrait who={view.player} />
      <div>
        <strong>{say(FIRST_NAME[view.player])}</strong>
        <ul>
          <li>{view.solo ? say('[you:Seul|Seule] : les deux zones', { you: FIRST_NAME[view.player] }) : say('Zone {zone}', { zone: view.zone ?? '' })}</li>
          {me && <li>{say('Intégrité : {integrity}', { integrity: me.integrity })}</li>}
          {lines.map((text, index) => <li key={index}><bdi>{say(text)}</bdi></li>)}
        </ul>
      </div>
    </section>
  )
}
