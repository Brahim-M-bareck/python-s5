import { Portrait } from '../shared/Portrait'
import { Notes } from '../shared/RoomFrame'
import { ChallengePanel, Others, Points } from '../shared/TopPanels'
import type { Note } from '../shared/useRoom'
import { of } from '../shared/words'
import { FIRST_NAME, type CharacterId, type FloorOneView } from './types'

const FRAGMENT = {
  true: 'Fragment : il entrera dans la serrure',
  n: 'Fragment gravé d’un N : la serrure le refuse',
  unknown: 'Fragment : pas encore examiné',
}
const TITLE: Record<FloorOneView['phase'], string> = {
  wrist: 'Le poignet', door: 'La porte', dark: 'Le noir', last_call: 'Dernier appel',
  reveal: 'La lettre', finished: 'Le palier',
}

interface TopBarProps {
  view: FloorOneView
  points: Record<CharacterId, number>
  notes: Note[]
}

/** Bandeau du haut : défi, tours, règle, serrure, derniers faits et autres personnages. */
export function TopBar({ view, points, notes }: TopBarProps) {
  const counted = view.phase === 'wrist' || view.phase === 'door' || view.phase === 'dark'
  return (
    <div className="top">
      <div className="left">
        <ChallengePanel
          title={TITLE[view.phase]} rule={view.rule} stakes={view.stakes}
          turn={counted ? view.turn : null} maxTurns={view.max_turns}
        >
          {view.phase === 'door' && !view.door_ready && (
            <p className="lock">Serrure : {view.inserted} fragment{view.inserted > 1 ? 's' : ''} sur 3</p>
          )}
        </ChallengePanel>
        <Notes notes={notes} />
      </div>
      <Others view={view} points={points} note={(c) => (c.promised ? '« Je reviens »' : null)} />
    </div>
  )
}

/** Carte du joueur : ses points, son bracelet et ce qu'il possède. */
export function PlayerCard({ view, points }: { view: FloorOneView; points: number }) {
  const { bracelet, received_code: code } = view
  return (
    <section className="me">
      <Portrait who={view.player} />
      <div>
        <strong>{FIRST_NAME[view.player]}</strong>
        <Points value={points} />
        <ul>
          {view.phase === 'wrist' && (
            <li>Mon bracelet : code {of(bracelet.target)} <kbd>{bracelet.digits}</kbd></li>
          )}
          {view.phase === 'wrist' && code && (
            <li>
              {FIRST_NAME[code.giver]} m’a {code.public ? 'montré' : 'chuchoté'} <kbd>{code.digits}</kbd>
            </li>
          )}
          {view.fragment && <li>{FRAGMENT[view.fragment]}</li>}
          {view.personal_object && <li>Dans le coffre : {view.personal_object}</li>}
        </ul>
      </div>
    </section>
  )
}
