import { useSay } from '../shared/language'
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
  const say = useSay()
  const counted = view.phase === 'wrist' || view.phase === 'door' || view.phase === 'dark'
  return (
    <div className="top">
      <div className="left">
        <ChallengePanel
          title={TITLE[view.phase]} rule={view.rule} stakes={view.stakes}
          turn={counted ? view.turn : null} maxTurns={view.max_turns}
        >
          {view.phase === 'door' && !view.door_ready && (
            <p className="lock">
              {say(view.inserted > 1 ? 'Serrure : {count} fragments sur 3' : 'Serrure : {count} fragment sur 3', { count: view.inserted })}
            </p>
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
  const say = useSay()
  const { bracelet, received_code: code } = view
  return (
    <section className="me">
      <Portrait who={view.player} />
      <div>
        <strong>{say(FIRST_NAME[view.player])}</strong>
        <Points value={points} />
        <ul>
          {view.phase === 'wrist' && (
            <li>
              {say('Mon bracelet : code {of}', { of: of(bracelet.target), name: FIRST_NAME[bracelet.target] })}{' '}
              <kbd>{bracelet.digits}</kbd>
            </li>
          )}
          {view.phase === 'wrist' && code && (
            <li>
              {say(code.public ? '{name} m’a montré' : '{name} m’a chuchoté', { name: FIRST_NAME[code.giver] })}{' '}
              <kbd>{code.digits}</kbd>
            </li>
          )}
          {view.fragment && <li>{say(FRAGMENT[view.fragment])}</li>}
          {view.personal_object && <li>{say('Dans le coffre : {object}', { object: view.personal_object })}</li>}
        </ul>
      </div>
    </section>
  )
}
