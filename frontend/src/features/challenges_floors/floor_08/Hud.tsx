/** Aucun dossier n'est construit côté client ; seul le serveur décide de son accès. */

import { useSay } from '../shared/language'
import { Portrait } from '../shared/Portrait'
import { Notes } from '../shared/RoomFrame'
import { ChallengePanel, Others } from '../shared/TopPanels'
import type { Note } from '../shared/useRoom'
import { FIRST_NAME, type CharacterId, type FloorEightView } from './types'

export function Stations({ view }: { view: FloorEightView }) {
  const say = useSay()
  return (
    <details className="f08-stations">
      <summary>{say('Stations activées : {count} sur {required}', {
        count: view.stations.filter((s) => s.activated).length, required: view.required_activations,
      })}</summary>
      <ul>{view.stations.map((s) => (
        <li key={s.id}>
          <strong>{say(FIRST_NAME[s.owner])}</strong>{' — '}
          {say(s.activated ? 'Activée' : 'Inactive')}
          {s.fragment && <p>{say(s.fragment)}</p>}
        </li>
      ))}</ul>
    </details>
  )
}

export function TopBar({ view, notes }: { view: FloorEightView; notes: Note[] }) {
  const say = useSay()
  const points = Object.fromEntries(view.characters.map((c) => [c.id, c.points])) as Record<CharacterId, number>
  return (
    <div className="top">
      <div className="left">
        <ChallengePanel title="La Vérité" rule={view.rule} stakes={view.stakes}
          turn={view.phase === 'play' ? view.turn : null} maxTurns={view.max_turns}>
          <Stations view={view} />
        </ChallengePanel>
        <Notes notes={notes} />
      </div>
      <Others view={view} points={points} note={(c) => say('Intégrité : {integrity}', { integrity: c.integrity })} />
    </div>
  )
}

export function ReadingArea({ view }: { view: FloorEightView }) {
  const say = useSay()
  return (
    <section className="f08-reading" aria-label={say('Espace de lecture')}>
      <h2>{say('Espace de lecture')}</h2>
      <p>{say('Lire ne publie rien. Seul le propriétaire peut publier après lecture.')}</p>
      {view.files.length === 0 && <p>{say('Aucun dossier lu ou publié à afficher.')}</p>}
      {view.files.map((file) => (
        <details key={file.owner}>
          <summary>
            <bdi>{say(FIRST_NAME[file.owner])} — {say(file.title)}</bdi>{' · '}
            {say(file.public ? 'Public' : 'Lecture privée')}
          </summary>
          {file.paragraphs.map((text, index) => <p key={index} dir="auto">{say(text)}</p>)}
        </details>
      ))}
      {view.grants.length > 0 && <details>
        <summary>{say('Vos autorisations de lecture')}</summary>
        <ul>{view.grants.map((grant) => <li key={`${grant.owner}-${grant.grantee}`}>
          {say('{owner} autorise {grantee} à lire son dossier.', {
            owner: FIRST_NAME[grant.owner], grantee: FIRST_NAME[grant.grantee],
          })}
        </li>)}</ul>
      </details>}
    </section>
  )
}

export function PlayerCard({ view }: { view: FloorEightView }) {
  const say = useSay()
  const me = view.characters.find((c) => c.id === view.player)
  return (
    <section className="me f08-player">
      <Portrait who={view.player} />
      <div>
        <strong>{say(FIRST_NAME[view.player])}</strong>
        {me && <p>{say('Intégrité : {integrity}', { integrity: me.integrity })}</p>}
        <p>{say('Crédits : {count}', { count: view.credits })}</p>
        <ReadingArea view={view} />
      </div>
    </section>
  )
}
