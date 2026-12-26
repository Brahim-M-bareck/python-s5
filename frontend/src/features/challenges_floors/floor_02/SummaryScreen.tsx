import { useEffect, useRef } from 'react'
import { Portrait } from '../shared/Portrait'
import { IMPRESSION_OF_YOU } from '../shared/words'
import { tally } from './describe'
import { FIRST_NAME, type CharacterId, type FloorTwoView, type Summary } from './types'
import { typeset } from './typography'

const names = (list: CharacterId[]) => list.map((who) => FIRST_NAME[who]).join(', ')

/** Le faux archivé et ses responsables, vus par le joueur. */
function forgeryText({ title, depositor, signer }: NonNullable<Summary['forgery']>, player: CharacterId) {
  const by = (who: CharacterId) => (who === player ? 'vous' : FIRST_NAME[who])
  return `Le faux archivé : ${title}. Dépôt : ${by(depositor)}.${signer ? ` Signature : ${by(signer)}.` : ''}`
}

/** Bilan de l'étage 2 : issue, points expliqués, votes, aveux, paroles rompues et souvenir. */
export function SummaryScreen({ view, onRestart }: { view: FloorTwoView; onRestart: () => void }) {
  const { summary } = view
  const heading = useRef<HTMLHeadingElement>(null)
  useEffect(() => heading.current?.focus(), []) // nouvel écran : la lecture reprend au titre
  if (!summary) return null
  const title = summary.game_over
    ? 'Ils ont choisi votre nom'
    : summary.success
      ? 'Trois vérités, un secret'
      : summary.eliminated ? `Vous avancez sans ${FIRST_NAME[summary.eliminated]}` : 'Le bureau ferme sans vous croire'
  return (
    <main className="summary">
      <h1 ref={heading} tabIndex={-1}>{title}</h1>
      <blockquote>{summary.memory}</blockquote>
      <ul className="results">
        {view.characters.map((c) => {
          const account = summary.points[c.id]
          return (
            <li key={c.id} className={c.eliminated ? 'gone' : ''}>
              <Portrait who={c.id} mood={c.eliminated ? 'betrayal' : summary.success ? 'smile' : 'sad'} />
              <strong>{FIRST_NAME[c.id]}</strong>
              <b className="bracelet">
                <span className="visually-hidden">Points : </span>
                {account?.before} → {account?.after}
              </b>
              <span className="fate">
                {c.eliminated ? 'Le sol de verre est descendu'
                  : c.id === view.player ? 'Vous' : IMPRESSION_OF_YOU[summary.impressions[c.id] ?? 'NEUTRAL']}
              </span>
              <ul className="account">
                {account?.changes.map((change, index) => (
                  <li key={index}>
                    <b>{change.delta > 0 ? '+' : '−'}{Math.abs(change.delta)}</b> {change.reason}
                  </li>
                ))}
              </ul>
            </li>
          )
        })}
      </ul>
      <div className="facts">
        {summary.success && <p>Une vérité est restée dans l’ombre. Quelqu’un la retrouvera à l’étage 7.</p>}
        {summary.forgery && <p>{typeset(forgeryText(summary.forgery, view.player))}</p>}
        {summary.timed_out && <p>Le temps a manqué. Le bureau a fermé avant la troisième vérité.</p>}
        {summary.votes && <p>{typeset(`Total des voix. ${tally(summary.votes, view.player)}`)}</p>}
        {summary.confessed.length > 0 && <p>{typeset(`Aveux : ${names(summary.confessed)}.`)}</p>}
        {summary.word_broken.length > 0 && <p>{typeset(`Parole rompue : ${names(summary.word_broken)}.`)}</p>}
        <h2>Vos décisions</h2>
        {summary.decisions.length > 0
          ? <ol>{summary.decisions.map((text, index) => <li key={index}>{text}</li>)}</ol>
          : <p>Vous n’avez rien décidé. C’est aussi un choix.</p>}
      </div>
      <button className="primary" onClick={onRestart}>Recommencer depuis l’étage 1</button>
    </main>
  )
}
