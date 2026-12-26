/** Les six documents du bureau. On en choisit un, puis on choisit quoi en faire. */

import { useRef, useState, type KeyboardEvent } from 'react'
import { Actions } from '../shared/Actions'
import { useDeliberateKeys, useFocusWhenLost } from '../shared/focus'
import { verdict } from './describe'
import { FIRST_NAME, type CharacterId, type DocumentView, type FloorTwoView, type GameOption } from './types'
import { typeset } from './typography'

interface DeskProps {
  view: FloorTwoView
  onHover: (option: GameOption | null) => void
  onChoose: (option: GameOption) => void
}

/** Pas à faire parmi les cartes pour chaque flèche. */
const STEPS: Record<string, number> = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }

/**
 * Au clavier, les cartes forment un seul arrêt de Tab : les flèches passent de l'une à l'autre et
 * Tab mène aux actions. Le focus arrive sur une carte, jamais sur « Attendre » : lire un dialogue
 * à coups d'Espace ne peut donc pas faire passer un tour.
 */
export function Desk({ view, onHover, onChoose }: DeskProps) {
  const [selected, setSelected] = useState<string | null>(null)
  const { documents } = view
  const usable = documents.filter((d) => d.status !== 'archived')
  const [current, setCurrent] = useState(usable[0]?.id)
  const list = useRef<HTMLUListElement>(null)
  const start = useRef<HTMLButtonElement>(null)
  const guard = useDeliberateKeys()
  useFocusWhenLost(start)

  const options = view.options.filter((o) => (selected ? o.document === selected : !o.document))
  const chosen = documents.find((d) => d.id === selected)
  const spoken = chosen
    ? `${chosen.title} : ${options.length} actions. ${options.map((o, i) => `${i + 1}, ${o.label}`).join('. ')}.`
    : ''

  const move = (event: KeyboardEvent) => {
    guard(event)
    const step = STEPS[event.key]
    if (!step) return
    event.preventDefault()
    event.stopPropagation() // les flèches ne font pas marcher le personnage en même temps
    const index = usable.findIndex((d) => d.id === current)
    const next = usable[(index + step + usable.length) % usable.length]
    setCurrent(next.id)
    list.current?.querySelector<HTMLElement>(`[data-id="${next.id}"]`)?.focus()
  }

  return (
    <div className="desk-panel">
      <ul className="documents" ref={list} onKeyDown={move} aria-label="Documents du bureau">
        {documents.map((document) => (
          <li key={document.id}>
            <button
              className={`document ${document.status}`}
              data-id={document.id}
              ref={document.id === usable[0]?.id ? start : undefined}
              tabIndex={document.id === current ? 0 : -1}
              aria-pressed={document.id === selected}
              disabled={document.status === 'archived'}
              onFocus={() => setCurrent(document.id)}
              onClick={() => setSelected(document.id === selected ? null : document.id)}
            >
              <DocumentCard document={document} player={view.player} />
            </button>
          </li>
        ))}
      </ul>
      <p className="visually-hidden" role="status">{spoken}</p>
      {!selected && <p className="hint">Choisissez un document, ou laissez passer le tour.</p>}
      <Actions
        options={options} onHover={onHover} onChoose={onChoose} takesFocus={false}
        label={chosen ? `Que faire de ce document : ${chosen.title} ?` : 'Sans choisir de document'}
      />
    </div>
  )
}

/** Contenu d'une carte : état, texte s'il est connu du joueur, et annonces de chacun. */
function DocumentCard({ document, player }: { document: DocumentView; player: CharacterId }) {
  const { status, depositor, content } = document
  const name = (who: CharacterId) => (who === player ? 'Vous' : FIRST_NAME[who])
  const claims = Object.entries(document.claims) as [CharacterId, boolean][]
  return (
    <>
      <strong>{document.title}</strong>
      {status === 'proposed' && depositor && <em>Déposé par {depositor === player ? 'vous' : FIRST_NAME[depositor]}</em>}
      {status === 'archived' && <em>Archivé</em>}
      <span>{content ? content.text : 'Pas encore examiné'}</span>
      {claims.map(([who, isTrue]) => (
        <small key={who}>{typeset(`${name(who)} : ${verdict(isTrue)}`)}</small>
      ))}
    </>
  )
}
