import { useState, type ReactNode } from 'react'
import { Portrait } from './Portrait'
import { FIRST_NAME, type BaseCharacter, type CharacterId, type Impression } from './types'

const IMPRESSION: Record<Impression, string> = {
  ALLY: 'Confiance', NEUTRAL: 'Neutre', WARY: 'Méfiance', HOSTILE: 'Hostilité',
}

interface ChallengeProps {
  title: string
  rule: string
  stakes?: string // ce que l'on peut gagner ou perdre maintenant
  turn: number | null // null quand la phase ne compte pas de tours
  maxTurns: number
  children?: ReactNode
}

/** Défi en cours, tours écoulés et règle. La règle se replie pour libérer un petit écran. */
export function ChallengePanel({ title, rule, stakes, turn, maxTurns, children }: ChallengeProps) {
  const [open, setOpen] = useState(() => !window.matchMedia('(max-height: 520px), (max-width: 520px)').matches)
  return (
    <section className="challenge">
      <h2>{title}</h2>
      {turn !== null && (
        <p className="turns">
          {Array.from({ length: maxTurns }, (_, index) => (
            <i key={index} className={index < turn ? 'spent' : ''} />
          ))}
          <span>Tour {turn} sur {maxTurns}</span>
        </p>
      )}
      <details open={open} onToggle={(event) => setOpen(event.currentTarget.open)}>
        <summary>{open ? 'Masquer la règle' : 'Lire la règle'}</summary>
        <p className="rule">{rule}</p>
        {stakes && <p className="rule stakes">{stakes}</p>}
      </details>
      {children}
    </section>
  )
}

/** Points affichés par un bracelet, avec leur unité pour les lecteurs d'écran. */
export const Points = ({ value }: { value: number }) => (
  <b className="bracelet">{value}<span className="visually-hidden"> point{value > 1 ? 's' : ''}</span></b>
)

interface OthersProps<C extends BaseCharacter> {
  view: { player: CharacterId; characters: C[] }
  points: Record<CharacterId, number>
  note: (character: C) => string | null // promesse ou parole donnée
}

/** Les autres personnages : points, impression et engagement public. */
export function Others<C extends BaseCharacter>({ view, points, note }: OthersProps<C>) {
  return (
    <ul className="others">
      {view.characters.filter((c) => c.id !== view.player).map((c) => {
        const text = note(c)
        return (
          <li key={c.id} className={c.eliminated ? 'gone' : ''}>
            <Portrait who={c.id} mood={c.impression === 'HOSTILE' ? 'angry' : 'neutral'} />
            <div>
              <strong>{FIRST_NAME[c.id]}</strong>
              {c.eliminated && <span className="fate">Éliminé{c.id === 'lena' || c.id === 'emma' ? 'e' : ''}</span>}
              {c.impression && !c.eliminated && <span className={`impression ${c.impression}`}>{IMPRESSION[c.impression]}</span>}
              {text && <span className="promise">{text}</span>}
            </div>
            <Points value={points[c.id]} />
          </li>
        )
      })}
    </ul>
  )
}
