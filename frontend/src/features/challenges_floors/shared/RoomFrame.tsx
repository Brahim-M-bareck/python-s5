import { useEffect, useRef, useState, type ReactNode, type RefObject } from 'react'
import type { ApiError } from './api'
import { Dialogue, type Line } from './Dialogue'
import { isMuted, setMuted } from './sound'
import type { Note } from './useRoom'
import { speakerName } from './words'

interface Props {
  holder: RefObject<HTMLDivElement | null>
  top: ReactNode
  line: Line | null
  notes?: Note[]
  status?: string // autre phrase à lire à voix haute, par exemple un tour sans choix
  busy: boolean
  error: ApiError | null
  onNext: () => void
  onQuit: () => void
  /** Prévient la pièce de la hauteur d'écran que les panneaux occupent. */
  cover?: (top: number, bottom: number) => void
  cinema?: boolean // image plein écran : seuls le dialogue et le bouton du son restent
  children: ReactNode // panneaux affichés quand c'est au joueur de choisir
}

const NARROW = '(max-width: 900px)' // même limite que dans game.css

/** Cadre commun aux étages : pièce animée, bandeau, dialogue, erreurs et bouton du son. */
export function RoomFrame(props: Props) {
  const { holder, top, line, notes = [], status, busy, error, onNext, onQuit, cover, cinema = false, children } = props
  const [silent, setSilent] = useState(isMuted)
  const frame = useRef<HTMLElement>(null)
  const bottom = useRef<HTMLDivElement>(null)
  const lost = error?.code === 'NOT_FOUND'
  const unloaded = error?.code === 'SCENE'
  const choosing = !busy && !line && !lost

  // Sur grand écran, les panneaux sont dans les coins et le centre reste libre. Sur petit
  // écran, ils prennent toute la largeur : la caméra se place alors entre les deux bandes.
  useEffect(() => {
    if (!cover || !bottom.current) return
    const measure = () => {
      const below = bottom.current?.offsetHeight ?? 0
      const above = frame.current?.querySelector<HTMLElement>('.top')?.offsetHeight ?? 0
      const height = window.innerHeight
      if (window.matchMedia(NARROW).matches) cover(Math.min(above, height * 0.4), Math.min(below, height * 0.6))
      else cover(0, Math.min(Math.max(below, height * 0.2), height * 0.35))
    }
    const observer = new ResizeObserver(measure)
    observer.observe(bottom.current)
    window.addEventListener('resize', measure)
    return () => {
      observer.disconnect()
      window.removeEventListener('resize', measure)
    }
  }, [cover])

  const speaker = line && speakerName(line.speaker)
  const spoken = line ? `${speaker ? `${speaker} : ` : ''}${line.text}` : (status ?? notes.at(-1)?.text ?? '')
  return (
    <main className={cinema ? 'room cinema' : 'room'} ref={frame}>
      <div className="stage" ref={holder} />
      {top}
      {/* Zone unique et permanente : les lecteurs d'écran y entendent chaque phrase. */}
      <p className="visually-hidden" aria-live="polite">{spoken}</p>
      <div className="bottom" ref={bottom}>
        <button className="mute" onClick={() => { setMuted(!silent); setSilent(!silent) }}>
          {silent ? 'Activer le son' : 'Couper le son'}
        </button>
        {error && (
          <p className="error" role="alert">
            {error.message}{' '}
            {lost && <button onClick={onQuit}>Nouvelle partie</button>}
            {unloaded && <button onClick={() => window.location.reload()}>Réessayer</button>}
          </p>
        )}
        {line && <Dialogue key={line.id} line={line} onNext={onNext} />}
        {choosing && children}
      </div>
    </main>
  )
}

/** Derniers faits : qui a gagné ou perdu un point, et pourquoi. */
export function Notes({ notes }: { notes: Note[] }) {
  if (notes.length === 0) return null
  return <ul className="notes" aria-hidden="true">{notes.map((n) => <li key={n.id}>{n.text}</li>)}</ul>
}
