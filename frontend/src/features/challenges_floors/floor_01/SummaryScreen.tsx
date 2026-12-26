import { useEffect, useRef, useState } from 'react'
import { Portrait } from '../shared/Portrait'
import { IMPRESSION_OF_YOU } from '../shared/words'
import { FIRST_NAME, type CharacterId, type FloorOneView } from './types'

const names = (list: CharacterId[]) => list.map((who) => FIRST_NAME[who]).join(', ')

interface Props {
  view: FloorOneView
  onRestart: () => void
  onClimb: () => Promise<void>
}

/** Bilan de l'étage : qui a survécu, qui a tenu parole, et le souvenir rendu au joueur. */
export function SummaryScreen({ view, onRestart, onClimb }: Props) {
  const [climbing, setClimbing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const heading = useRef<HTMLHeadingElement>(null)
  useEffect(() => heading.current?.focus(), []) // nouvel écran : la lecture reprend au titre
  const summary = view.summary
  if (!summary) return null
  return (
    <main className="summary">
      <h1 ref={heading} tabIndex={-1}>{summary.title}</h1>
      <blockquote>{summary.memory}</blockquote>
      <ul className="results">
        {view.characters.map((c) => (
          <li key={c.id} className={c.eliminated ? 'gone' : ''}>
            <Portrait who={c.id} mood={c.eliminated ? 'betrayal' : summary.success ? 'smile' : 'sad'} />
            <strong>{FIRST_NAME[c.id]}</strong>
            <b className="bracelet">
              <span className="visually-hidden">Points : </span>
              {summary.points[c.id].before} → {summary.points[c.id].after}
            </b>
            <span className="fate">
              {c.eliminated
                ? `Éliminé${c.id === 'lena' || c.id === 'emma' ? 'e' : ''} : le sol de verre est descendu`
                : c.id === view.player ? 'Vous' : IMPRESSION_OF_YOU[summary.impressions[c.id] ?? 'NEUTRAL']}
            </span>
            <ul className="account">
              {summary.points[c.id].changes.map((change, index) => (
                <li key={index}>
                  <b>{change.delta > 0 ? '+' : '−'}{Math.abs(change.delta)}</b> {change.reason}
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ul>
      <div className="facts">
        <h2>Ce qui s’est passé</h2>
        {summary.facts.map((fact) => <p key={fact}>{fact}</p>)}
        {summary.promises_kept.length > 0 && <p>Promesse tenue : {names(summary.promises_kept)}.</p>}
        {summary.promises_broken.length > 0 && (
          <p>« Je reviens », puis personne : {names(summary.promises_broken)}.</p>
        )}
        <h2>Vos décisions</h2>
        {summary.decisions.length > 0
          ? <ol>{summary.decisions.map((text, index) => <li key={index}>{text}</li>)}</ol>
          : <p>Vous n’avez rien décidé. C’est aussi un choix.</p>}
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      {view.can_continue && (
        <button
          className="primary"
          disabled={climbing}
          onClick={() => {
            setClimbing(true)
            onClimb().catch((reason: Error) => { setError(reason.message); setClimbing(false) })
          }}
        >
          Monter à l’étage 2
        </button>
      )}
      <button className={view.can_continue ? 'quiet' : 'primary'} onClick={onRestart}>
        Recommencer l’étage
      </button>
    </main>
  )
}
