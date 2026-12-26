import { useEffect, useRef, useState } from 'react'
import { isForAnotherControl, useFocusWhenLost } from './focus'
import { Portrait } from './Portrait'
import { sounds } from './sound'
import { SERVER } from './server'
import type { GameEvent } from './types'
import { speakerName } from './words'

export interface Line {
  id: number
  speaker: GameEvent['actor']
  text: string
  mood: string
}

const calm = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

/**
 * Boîte de dialogue : le texte s'écrit lettre par lettre ; un appui l'achève, un autre
 * continue. Le lecteur d'écran, lui, reçoit la phrase entière par la zone de `RoomFrame`.
 */
export function Dialogue({ line, onNext }: { line: Line; onNext: () => void }) {
  const [shown, setShown] = useState(() => (calm() ? line.text.length : 0))
  const box = useRef<HTMLButtonElement>(null)
  useFocusWhenLost(box)
  const done = shown >= line.text.length

  useEffect(() => {
    if (done) return
    const timer = window.setTimeout(() => {
      setShown((count) => count + 1)
      if (shown % 3 === 0) sounds.letter()
    }, 24)
    return () => window.clearTimeout(timer)
  }, [shown, done])

  useEffect(() => {
    const advance = (event: KeyboardEvent) => {
      if (event.repeat || (event.key !== ' ' && event.key !== 'Enter')) return
      if (isForAnotherControl(event, box.current)) return // par exemple le bouton du son
      event.preventDefault()
      if (done) onNext()
      else setShown(line.text.length)
    }
    window.addEventListener('keydown', advance)
    return () => window.removeEventListener('keydown', advance)
  }, [done, line.text.length, onNext])

  const name = speakerName(line.speaker)
  const person = line.speaker === 'axiome' || line.speaker === 'archivist' ? null : line.speaker
  return (
    <button
      ref={box}
      className={`dialogue ${person || line.speaker === 'archivist' ? '' : 'voice'}`}
      onClick={() => (done ? onNext() : setShown(line.text.length))}
    >
      {person && <Portrait who={person} mood={line.mood} />}
      {line.speaker === 'archivist' && (
        <img className="portrait" src={`${SERVER}/media/maps/floor_02/archivist.png`} alt="" />
      )}
      <span className="speech">
        {name && <strong>{name}</strong>}
        <span className="visually-hidden">{line.text}</span>
        <span aria-hidden="true">{line.text.slice(0, shown)}</span>
      </span>
      <small className={done ? 'ready' : ''}>Espace pour continuer</small>
    </button>
  )
}
