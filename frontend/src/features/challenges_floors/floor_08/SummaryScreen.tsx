import { useEffect, useRef } from 'react'
import { LanguageSwitch } from '../shared/LanguageSwitch'
import { useSay } from '../shared/language'
import { Portrait } from '../shared/Portrait'
import { ReadingArea, Stations } from './Hud'
import { FIRST_NAME, type FloorEightView } from './types'

export function SummaryScreen({ view, onRestart }: { view: FloorEightView; onRestart: () => void }) {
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
          return <li key={c.id} className={c.eliminated ? 'gone' : ''}>
            <Portrait who={c.id} mood={c.eliminated ? 'betrayal' : 'neutral'} />
            <strong>{say(FIRST_NAME[c.id])}</strong>
            <b className="bracelet"><span className="visually-hidden">{say('Intégrité :')} </span>
              <bdi dir="ltr">{account?.before} → {account?.after}</bdi></b>
            <span>{say('Crédits : {count}', { count: c.points })}</span>
            {c.eliminated && <span>{say('[who:Éliminé|Éliminée]', { who: FIRST_NAME[c.id] })}</span>}
          </li>
        })}
      </ul>
      <Stations view={view} />
      <ReadingArea view={view} />
      <p>{say(summary.game_over
        ? 'Votre participation à l’expérience est terminée.'
        : 'L’étage 9 n’est pas encore ouvert. Votre progression est sauvegardée.')}</p>
      <button className="primary" onClick={onRestart}>{say('Recommencer depuis l’étage 1')}</button>
    </main>
  )
}
