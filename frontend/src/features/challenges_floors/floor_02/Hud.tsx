import { useSay } from '../shared/language'
import { Portrait } from '../shared/Portrait'
import { Notes } from '../shared/RoomFrame'
import { ChallengePanel, Others, Points } from '../shared/TopPanels'
import type { Note } from '../shared/useRoom'
import { of } from '../shared/words'
import { verdict } from './describe'
import { FIRST_NAME, type CharacterId, type FloorTwoView } from './types'

const TITLE: Record<FloorTwoView['phase'], string> = {
  file: 'Le dossier', desk: 'Le bureau', vote: 'Le vote', finished: 'La photographie',
}
const FATE = { returned: 'rendu', shredded: 'détruit', kept: 'gardé' }

interface TopBarProps {
  view: FloorTwoView
  points: Record<CharacterId, number>
  archived: number // compté en direct, pendant que le tour se joue
  notes: Note[]
}

/** Bandeau du haut : défi, tours, règle, places, derniers points et autres survivants. */
export function TopBar({ view, points, archived, notes }: TopBarProps) {
  const say = useSay()
  return (
    <div className="top">
      <div className="left">
        <ChallengePanel
          title={TITLE[view.phase]}
          rule={view.rule}
          turn={view.phase === 'file' || view.phase === 'desk' ? view.turn : null}
          maxTurns={view.max_turns}
        >
          {view.phase === 'desk' && <p className="lock">{say('Archivés : {count} sur {places}', { count: archived, places: view.places })}</p>}
        </ChallengePanel>
        <Notes notes={notes} />
      </div>
      <Others
        view={view}
        points={points}
        note={(c) => (c.gave_word ? 'Vous a donné sa parole' : c.has_my_word ? 'A votre parole' : null)}
      />
    </div>
  )
}

/** Carte du joueur : points et dossier qu'il a trouvé. */
export function PlayerCard({ view, points }: { view: FloorTwoView; points: number }) {
  const say = useSay()
  const { file } = view
  const state = file.fate ? FATE[file.fate] : file.opened ? 'ouvert' : 'scellé'
  return (
    <section className="me">
      <Portrait who={view.player} />
      <div>
        <strong>{say(FIRST_NAME[view.player])}</strong>
        <Points value={points} />
        <ul>
          <li>
            {say('Dossier {of} : {state}', { of: of(file.subject), name: FIRST_NAME[file.subject], state })}
          </li>
          {file.clue && (
            <li>{say('Indice : {title}, {verdict}', { title: file.clue.title, verdict: verdict(file.clue.is_true) })}</li>
          )}
        </ul>
      </div>
    </section>
  )
}
