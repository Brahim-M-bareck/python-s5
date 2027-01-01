/** Bilan public : verdict et conséquences, jamais le nombre ou l'auteur des voix. */

import { useEffect, useRef } from 'react'
import { LanguageSwitch } from '../shared/LanguageSwitch'
import { useSay } from '../shared/language'
import { Portrait } from '../shared/Portrait'
import { FIRST_NAME, type FloorSevenView } from './types'

export function SummaryScreen({ view, onRestart }: { view: FloorSevenView; onRestart: () => void }) {
  const say = useSay()
  const heading = useRef<HTMLHeadingElement>(null)
  useEffect(() => heading.current?.focus(), [])
  const { summary } = view
  if (!summary) return null
  return (
    <main className="summary">
      <div className="tools"><LanguageSwitch /></div>
      <h1 ref={heading} tabIndex={-1}>{say(summary.title)}</h1>
      <ul className="results">
        {view.characters.map((c) => {
          const account = summary.integrity[c.id]
          const who = FIRST_NAME[c.id]
          return (
            <li key={c.id} className={c.eliminated ? 'gone' : ''}>
              <Portrait who={c.id} mood={c.eliminated ? 'betrayal' : c.id === summary.convicted ? 'sad' : 'neutral'} />
              <strong>{say(who)}</strong>
              <b className="bracelet"><span className="visually-hidden">{say('Intégrité :')} </span>
                <bdi dir="ltr">{account?.before} → {account?.after}</bdi></b>
              <span>{say('Crédits : {count}', { count: c.points })}</span>
              <span className="fate">{c.eliminated
                ? say('[who:Éliminé|Éliminée]', { who })
                : c.id === summary.convicted ? say('[who:Condamné|Condamnée]', { who }) : null}</span>
            </li>
          )
        })}
      </ul>
      <div className="facts">
        {summary.facts.map((fact, index) => <p key={index}>{say(fact)}</p>)}
        {summary.game_over
          ? <p>{say('Votre participation à l’expérience est terminée.')}</p>
          : <p>{say('L’étage 8 n’est pas encore ouvert. La suite arrive bientôt.')}</p>}
      </div>
      <button className="primary" onClick={onRestart}>{say('Recommencer depuis l’étage 1')}</button>
    </main>
  )
}
