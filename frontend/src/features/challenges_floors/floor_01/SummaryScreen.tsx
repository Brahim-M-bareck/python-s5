import { useEffect, useRef, useState } from 'react'
import { LanguageSwitch } from '../shared/LanguageSwitch'
import { listing, useSay } from '../shared/language'
import { Portrait } from '../shared/Portrait'
import { IMPRESSION_OF_YOU } from '../shared/words'
import { FIRST_NAME, type CharacterId, type FloorOneView } from './types'

const names = (list: CharacterId[]) => listing(list.map((who) => FIRST_NAME[who]))

interface Props {
  view: FloorOneView
  onRestart: () => void
  onClimb: () => Promise<void>
}

/** Bilan de l'étage : qui a survécu, qui a tenu parole, et le souvenir rendu au joueur. */
export function SummaryScreen({ view, onRestart, onClimb }: Props) {
  const say = useSay()
  const [climbing, setClimbing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const heading = useRef<HTMLHeadingElement>(null)
  useEffect(() => heading.current?.focus(), []) // nouvel écran : la lecture reprend au titre
  const summary = view.summary
  if (!summary) return null
  return (
    <main className="summary">
      <div className="tools"><LanguageSwitch /></div>
      <h1 ref={heading} tabIndex={-1}>{say(summary.title)}</h1>
      <blockquote>{say(summary.memory)}</blockquote>
      <ul className="results">
        {view.characters.map((c) => {
          const who = FIRST_NAME[c.id]
          return (
            <li key={c.id} className={c.eliminated ? 'gone' : ''}>
              <Portrait who={c.id} mood={c.eliminated ? 'betrayal' : summary.success ? 'smile' : 'sad'} />
              <strong>{say(who)}</strong>
              <b className="bracelet">
                <span className="visually-hidden">{say('Points :')} </span>
                <bdi dir="ltr">{summary.points[c.id].before} → {summary.points[c.id].after}</bdi>
              </b>
              <span className="fate">
                {c.eliminated
                  ? say('[who:Éliminé|Éliminée] : le sol de verre est descendu', { who })
                  : say(c.id === view.player ? 'Vous' : IMPRESSION_OF_YOU[summary.impressions[c.id] ?? 'NEUTRAL'], { who })}
              </span>
              <ul className="account">
                {summary.points[c.id].changes.map((change, index) => (
                  <li key={index}>
                    <b dir="ltr">{change.delta > 0 ? '+' : '−'}{Math.abs(change.delta)}</b> {say(change.reason)}
                  </li>
                ))}
              </ul>
            </li>
          )
        })}
      </ul>
      <div className="facts">
        <h2>{say('Ce qui s’est passé')}</h2>
        {summary.facts.map((fact, index) => <p key={index}>{say(fact)}</p>)}
        {summary.promises_kept.length > 0 && (
          <p>{say('Promesse tenue : {names}.', { names: names(summary.promises_kept) })}</p>
        )}
        {summary.promises_broken.length > 0 && (
          <p>{say('« Je reviens », puis personne : {names}.', { names: names(summary.promises_broken) })}</p>
        )}
        <h2>{say('Vos décisions')}</h2>
        {summary.decisions.length > 0
          ? <ol>{summary.decisions.map((text, index) => <li key={index}>{say(text)}</li>)}</ol>
          : <p>{say('Vous n’avez rien décidé. C’est aussi un choix.')}</p>}
      </div>
      {error && <p className="error" role="alert">{say(error)}</p>}
      {view.can_continue && (
        <button
          className="primary"
          disabled={climbing}
          onClick={() => {
            setClimbing(true)
            onClimb().catch((reason: Error) => { setError(reason.message); setClimbing(false) })
          }}
        >
          {say('Monter à l’étage 2')}
        </button>
      )}
      <button className={view.can_continue ? 'quiet' : 'primary'} onClick={onRestart}>
        {say('Recommencer l’étage')}
      </button>
    </main>
  )
}
