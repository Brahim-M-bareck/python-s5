import { useEffect, useRef, useState } from 'react'
import { LanguageSwitch } from '../shared/LanguageSwitch'
import { listing, together, tr, useSay } from '../shared/language'
import { Portrait } from '../shared/Portrait'
import { IMPRESSION_OF_YOU } from '../shared/words'
import { tally } from './describe'
import { FIRST_NAME, type CharacterId, type FloorTwoView, type Summary } from './types'

const names = (list: CharacterId[]) => listing(list.map((who) => FIRST_NAME[who]))

/** Le faux archivé et ses responsables, vus par le joueur. */
function forgeryText({ title, depositor, signer }: NonNullable<Summary['forgery']>, player: CharacterId) {
  const by = (who: CharacterId) => (who === player ? 'vous' : FIRST_NAME[who])
  const first = tr('Le faux archivé : {title}. Dépôt : {depositor}.', { title, depositor: by(depositor) })
  return signer ? together([first, tr('Signature : {signer}.', { signer: by(signer) })]) : first
}

/** Bilan de l'étage 2 : issue, points expliqués, votes, aveux, paroles rompues et souvenir. */
export function SummaryScreen({
  view, onRestart, onContinue,
}: { view: FloorTwoView; onRestart: () => void; onContinue?: () => Promise<void> }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(false)
  const continueGame = async () => {
    setBusy(true)
    setError(false)
    try { await onContinue?.() } catch { setError(true) }
    finally { setBusy(false) }
  }
  const say = useSay()
  const { summary } = view
  const heading = useRef<HTMLHeadingElement>(null)
  useEffect(() => heading.current?.focus(), []) // nouvel écran : la lecture reprend au titre
  if (!summary) return null
  const title = summary.game_over
    ? 'Ils ont choisi votre nom'
    : summary.success
      ? 'Trois vérités, un secret'
      : summary.eliminated ? 'Vous avancez sans {name}' : 'Le bureau ferme sans vous croire'
  return (
    <main className="summary">
      <div className="tools"><LanguageSwitch /></div>
      <h1 ref={heading} tabIndex={-1}>
        {say(title, { you: FIRST_NAME[view.player], name: summary.eliminated ? FIRST_NAME[summary.eliminated] : '' })}
      </h1>
      <blockquote>{say(summary.memory)}</blockquote>
      <ul className="results">
        {view.characters.map((c) => {
          const account = summary.points[c.id]
          const who = FIRST_NAME[c.id]
          return (
            <li key={c.id} className={c.eliminated ? 'gone' : ''}>
              <Portrait who={c.id} mood={c.eliminated ? 'betrayal' : summary.success ? 'smile' : 'sad'} />
              <strong>{say(who)}</strong>
              <b className="bracelet">
                <span className="visually-hidden">{say('Points :')} </span>
                <bdi dir="ltr">{account?.before} → {account?.after}</bdi>
              </b>
              <span className="fate">
                {say(c.eliminated ? 'Le sol de verre est descendu'
                  : c.id === view.player ? 'Vous' : IMPRESSION_OF_YOU[summary.impressions[c.id] ?? 'NEUTRAL'], { who })}
              </span>
              <ul className="account">
                {account?.changes.map((change, index) => (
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
        {summary.success && (
          <p>{say('Une vérité est restée dans l’ombre. Quelqu’un la retrouvera à l’étage 7.')}</p>
        )}
        {summary.forgery && <p>{say(forgeryText(summary.forgery, view.player))}</p>}
        {summary.timed_out && <p>{say('Le temps a manqué. Le bureau a fermé avant la troisième vérité.')}</p>}
        {summary.votes && <p>{say('Total des voix. {tally}', { tally: tally(summary.votes, view.player) })}</p>}
        {summary.confessed.length > 0 && <p>{say('Aveux : {names}.', { names: names(summary.confessed) })}</p>}
        {summary.word_broken.length > 0 && <p>{say('Parole rompue : {names}.', { names: names(summary.word_broken) })}</p>}
        <h2>{say('Vos décisions')}</h2>
        {summary.decisions.length > 0
          ? <ol>{summary.decisions.map((text, index) => <li key={index}>{say(text)}</li>)}</ol>
          : <p>{say('Vous n’avez rien décidé. C’est aussi un choix.')}</p>}
      </div>
      {onContinue && !summary.game_over && (
        <button className="primary" disabled={busy} onClick={() => void continueGame()}>
          {say('Continuer vers les étages 3 et 4')}
        </button>
      )}
      {error && <p role="alert">{say('Réessayer')}</p>}
      <button className="primary" onClick={onRestart}>{say('Recommencer depuis l’étage 1')}</button>
    </main>
  )
}
