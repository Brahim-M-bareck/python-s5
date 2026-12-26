import { useEffect, useRef } from 'react'
import { useDeliberateKeys, useFocusWhenLost } from './focus'
import { useSay, type Sayable } from './language'
import type { GameOption } from './types'

interface Props {
  options: GameOption[]
  onHover: (option: GameOption | null) => void
  onChoose: (option: GameOption) => void
  label?: Sayable
  takesFocus?: boolean // faux si un autre élément de la page doit recevoir le focus
}

/** Actions permises par le serveur. Les touches 1 à 9 les déclenchent aussi. */
export function Actions({
  options, onHover, onChoose, label = 'Que faites-vous ?', takesFocus = true,
}: Props) {
  const say = useSay()
  const first = useRef<HTMLButtonElement>(null)
  const guard = useDeliberateKeys()
  useFocusWhenLost(first, takesFocus)

  useEffect(() => {
    const press = (event: KeyboardEvent) => {
      const option = options[Number(event.key) - 1]
      if (option && !event.repeat) onChoose(option)
    }
    window.addEventListener('keydown', press)
    return () => window.removeEventListener('keydown', press)
  }, [onChoose, options])

  return (
    <div className="actions" role="group" aria-label={say(label)} onKeyDown={guard}>
      {options.map((option, index) => (
        <button
          key={option.id}
          ref={index === 0 ? first : undefined}
          onClick={() => onChoose(option)}
          onMouseEnter={() => onHover(option)}
          onMouseLeave={() => onHover(null)}
          onFocus={(event) => { if (event.target.matches(':focus-visible')) onHover(option) }}
          onBlur={() => onHover(null)}
        >
          <kbd>{index + 1}</kbd>
          <span><strong>{say(option.label)}</strong><small>{say(option.hint)}</small></span>
        </button>
      ))}
    </div>
  )
}
