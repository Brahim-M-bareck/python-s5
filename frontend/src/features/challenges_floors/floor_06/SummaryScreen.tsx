import { useEffect, useRef, useState } from 'react'
import { LanguageSwitch } from '../shared/LanguageSwitch'
import { useSay } from '../shared/language'
import { Portrait } from '../shared/Portrait'
import { FIRST_NAME, type FloorSixView } from './types'

/** Bilan de l'étage 6 : issue, intégrité de chacun et ce que le joueur a vu. */
export function SummaryScreen({ view, onRestart, onContinue }: {
  view: FloorSixView; onRestart: () => void; onContinue?: () => Promise<void>
}) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(false)
  const continueGame = async () => {
    setBusy(true)
    setError(false)
    try { await onContinue?.() } catch { setError(true) }
    finally { setBusy(false) }
  }
  const say = useSay()
  const heading = useRef<HTMLHeadingElement>(null)
  useEffect(() => heading.current?.focus(), []) // nouvel écran : la lecture reprend au titre
  const { summary } = view
  if (!summary) return null
  return (
    <main className="summary">
      <div className="tools"><LanguageSwitch /></div>
      <h1 ref={heading} tabIndex={-1}>{say(summary.game_over ? 'La pénalité vous a pris' : summary.title)}</h1>
      <ul className="results">
        {view.characters.map((c) => {
          const account = summary.integrity[c.id]
          const who = FIRST_NAME[c.id]
          return (
            <li key={c.id} className={c.eliminated ? 'gone' : ''}>
              <Portrait who={c.id} mood={c.eliminated ? 'betrayal' : c.protected ? 'smile' : 'sad'} />
              <strong>{say(who)}</strong>
              <b className="bracelet">
                <span className="visually-hidden">{say('Intégrité :')} </span>
                <bdi dir="ltr">{account?.before} → {account?.after}</bdi>
              </b>
              <span className="fate">
                {say(c.eliminated ? '[who:Éliminé|Éliminée]' : c.id === view.player ? 'Vous'
                  : c.protected ? '[who:Protégé|Protégée]' : 'Sans protection', { who })}
              </span>
            </li>
          )
        })}
      </ul>
      <div className="facts">
        {summary.facts.map((fact, index) => <p key={index}>{say(fact)}</p>)}
      </div>
      {view.can_continue && onContinue && !summary.game_over && (
        <button className="primary" disabled={busy} onClick={() => void continueGame()}>
          {say('Monter à l’étage 7')}
        </button>
      )}
      {error && <p role="alert">{say('Réessayer')}</p>}
      <button className="primary" onClick={onRestart}>{say('Recommencer depuis l’étage 1')}</button>
    </main>
  )
}
