import { useEffect } from 'react'
import { isForAnotherControl } from './focus'
import { useSay } from './language'
import type { GameOption } from './types'

const DELAY = 1700 // millisecondes : le temps de lire la raison

/**
 * Tour sans choix : la page dit pourquoi il n'y a rien à décider, puis joue la seule action.
 * Espace, Entrée ou un clic passent tout de suite à la suite.
 */
export function AutoTurn({ option, onDone }: { option: GameOption; onDone: (option: GameOption) => void }) {
  const say = useSay()
  useEffect(() => {
    const go = () => onDone(option)
    const timer = window.setTimeout(go, DELAY)
    const press = (event: KeyboardEvent) => {
      if (event.repeat || isForAnotherControl(event)) return
      if (event.key === ' ' || event.key === 'Enter') go()
    }
    window.addEventListener('keydown', press)
    return () => {
      window.clearTimeout(timer)
      window.removeEventListener('keydown', press)
    }
  }, [onDone, option])

  return (
    <div className="auto" onClick={() => onDone(option)}>
      <strong>{say(option.label)}</strong>
      <span>{say(option.hint)}</span>
      <i style={{ animationDuration: `${DELAY}ms` }} />
    </div>
  )
}
