import { useState, type ReactNode } from 'react'
import { useSay, type Sayable } from './language'
import { Portrait } from './Portrait'
import { FIRST_NAME, type BaseCharacter, type CharacterId, type Impression } from './types'

const IMPRESSION: Record<Impression, string> = {
  ALLY: 'Confiance', NEUTRAL: 'Neutre', WARY: 'Méfiance', HOSTILE: 'Hostilité',
}

interface ChallengeProps {
  title: Sayable
  rule: Sayable
  stakes?: Sayable // ce que l'on peut gagner ou perdre maintenant
  turn: number | null // null quand la phase ne compte pas de tours
  maxTurns: number
  children?: ReactNode
}

/** Défi en cours, tours écoulés et règle. La règle se replie pour libérer un petit écran. */
export function ChallengePanel({ title, rule, stakes, turn, maxTurns, children }: ChallengeProps) {
  const say = useSay()
  const [open, setOpen] = useState(() => !window.matchMedia('(max-height: 520px), (max-width: 520px)').matches)
  return (
    <section className="challenge">
      <h2>{say(title)}</h2>
      {turn !== null && (
        <p className="turns">
          {Array.from({ length: maxTurns }, (_, index) => (
            <i key={index} className={index < turn ? 'spent' : ''} />
          ))}
          <span>{say('Tour {turn} sur {max}', { turn, max: maxTurns })}</span>
        </p>
      )}
      <details open={open} onToggle={(event) => setOpen(event.currentTarget.open)}>
        <summary>{say(open ? 'Masquer la règle' : 'Lire la règle')}</summary>
        <p className="rule">{say(rule)}</p>
        {stakes && <p className="rule stakes">{say(stakes)}</p>}
      </details>
      {children}
    </section>
  )
}

/** Points affichés par un bracelet, avec leur unité pour les lecteurs d'écran. */
export function Points({ value }: { value: number }) {
  const say = useSay()
  const words = say(value > 1 ? '{count} points' : '{count} point', { count: value })
  return <b className="bracelet"><span aria-hidden="true">{value}</span><span className="visually-hidden">{words}</span></b>
}

interface OthersProps<C extends BaseCharacter> {
  view: { player: CharacterId; characters: C[] }
  points: Record<CharacterId, number>
  note: (character: C) => Sayable | null // promesse ou parole donnée
}

/** Les autres personnages : points, impression et engagement public. */
export function Others<C extends BaseCharacter>({ view, points, note }: OthersProps<C>) {
  const say = useSay()
  return (
    <ul className="others">
      {view.characters.filter((c) => c.id !== view.player).map((c) => {
        const text = note(c)
        const who = FIRST_NAME[c.id]
        return (
          <li key={c.id} className={c.eliminated ? 'gone' : ''}>
            <Portrait who={c.id} mood={c.impression === 'HOSTILE' ? 'angry' : 'neutral'} />
            <div>
              <strong>{say(who)}</strong>
              {c.eliminated && <span className="fate">{say('[who:Éliminé|Éliminée]', { who })}</span>}
              {c.impression && !c.eliminated && <span className={`impression ${c.impression}`}>{say(IMPRESSION[c.impression])}</span>}
              {text && <span className="promise">{say(text, { who })}</span>}
            </div>
            <Points value={points[c.id]} />
          </li>
        )
      })}
    </ul>
  )
}
